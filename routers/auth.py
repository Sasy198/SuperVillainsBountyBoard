# routers/auth.py: the routes to create an account and to log in, under /auth
from fastapi import APIRouter, Depends, HTTPException				# group of routes, read the login form, error codes
from fastapi.security import OAuth2PasswordRequestForm				# standard login form (username, password)
from auth import hash_password, verify_password, create_access_token	# our password and token functions
from schemas import UserCreate, UserOut								# registration data, answer without password
import storage														# read and save the users

router = APIRouter(
	prefix = '/auth',
	tags = ['auth']
)

'''
# [REGISTER] :: POST Method - create an account (201 Created, 409 if the username is taken)
POST http://127.0.0.1:8000/auth/register -> JSON Data
'''
@router.post('/register', status_code = 201, response_model = UserOut)
async def register(u:UserCreate):
	if storage.get_user_by_name(u.username) is not None:
		raise HTTPException(status_code = 409, detail = 'Username già registrato')
	# Only the fingerprint of the password is saved
	return storage.create_user(u.username, hash_password(u.password))

'''
# [LOGIN] :: POST Method - check username and password (sent as a form), return the token (401 if wrong)
POST http://127.0.0.1:8000/auth/login -> JSON Data
'''
@router.post('/login')
async def login(form:OAuth2PasswordRequestForm = Depends()):
	user = storage.get_user_by_name(form.username)
	# Same 401 if the user does not exist or the password is wrong
	if user is None or not verify_password(form.password, user['secret']):
		raise HTTPException(status_code = 401, detail = 'Username o password sbagliati', headers = {'WWW-Authenticate': 'Bearer'})
	return {
		'access_token': create_access_token(user['id']),
		'token_type': 'bearer'
	}
