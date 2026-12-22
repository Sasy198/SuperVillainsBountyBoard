# auth.py: the tools of the login. Password fingerprints, creation of the token and check of the token
from datetime import datetime, timedelta, timezone		# current time, a duration, UTC time: for the token expiry
from fastapi import Depends, HTTPException				# run a function before the route, answer with an error code
from fastapi.security import OAuth2PasswordBearer		# reads the token from the Authorization header
from jwt import encode, decode, InvalidTokenError		# PyJWT: create the token, check it, error of a bad token
from pwdlib import PasswordHash							# password fingerprints with Argon2
from config import JWT_SECRET_KEY, JWT_ALGORITHM, JWT_ACCESS_TOKEN_EXPIRE_MINUTES	# settings from .env
import storage											# to find the user written in the token

# Algorithm used for the password fingerprints (Argon2)
password_hash = PasswordHash.recommended()

# Where the token is requested: it also shows the Authorize button in /docs
oauth2_scheme = OAuth2PasswordBearer(tokenUrl = 'auth/login')

# Fingerprint of the password, the only thing we save
def hash_password(password):
	return password_hash.hash(password)

# True if the password matches the saved fingerprint
def verify_password(password, hashed_password):
	return password_hash.verify(password, hashed_password)

# Token with the user id (sub) and the expiry time (exp), signed with the secret key
def create_access_token(user_id):
	return encode(
		{
			'sub': str(user_id),	# subject: who the token belongs to
			'exp': datetime.now(timezone.utc) + timedelta(minutes = JWT_ACCESS_TOKEN_EXPIRE_MINUTES)
		},
		JWT_SECRET_KEY,
		algorithm = JWT_ALGORITHM
	)

# Read the token, check signature and expiry, return the user (401 if anything is wrong)
def get_current_user(token:str = Depends(oauth2_scheme)):
	# Same answer for every problem, so nobody learns which check failed
	error = HTTPException(status_code = 401, detail = 'Token non valido o scaduto', headers = {'WWW-Authenticate': 'Bearer'})
	try:
		# decode() checks the signature and the expiry: if one is wrong it raises InvalidTokenError
		payload = decode(token, JWT_SECRET_KEY, algorithms = [JWT_ALGORITHM])
		user = storage.get_user_by_id(int(payload['sub']))
	except (InvalidTokenError, KeyError, ValueError):
		raise error
	# Valid token, but the user no longer exists
	if user is None:
		raise error
	return user
