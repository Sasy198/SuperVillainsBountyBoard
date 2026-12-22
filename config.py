# config.py: the settings of the JWT login, read from the .env file
import os							# os.getenv reads a setting
from dotenv import load_dotenv		# copies the lines of .env into the settings

# Read the settings from the .env file (it is not on GitHub: copy .env.example)
load_dotenv()

# Secret key that signs the tokens: whoever knows it could create valid tokens
JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY')
# Signature algorithm (HS256)
JWT_ALGORITHM = os.getenv('JWT_ALGORITHM')
# Minutes before a token expires (int() because .env contains only text)
JWT_ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv('JWT_ACCESS_TOKEN_EXPIRE_MINUTES'))
