# schemas.py: the Pydantic models, i.e. the shape and the rules of the data that enter and leave the API.
# If the data sent break a rule, FastAPI answers 422 by itself, before running the route
from typing import Literal, Optional					# Literal: only the listed values; Optional: the value can also be None
from pydantic import BaseModel, Field, field_validator	# model that checks the data, rules of a field, custom rule

# Allowed values for the two "choice" fields
CaptureStatus = Literal['at_large', 'captured']
Severity = Literal['low', 'medium', 'high']

# Custom rule: remove the outer spaces and refuse a text made only of spaces
def not_blank(v):
	if v is None:
		return None
	v = v.strip()
	if v == '':
		raise ValueError('non può essere vuoto')
	return v

# Body of POST /api/supervillains (avatar and video are file names in static/img/avatars/ and static/video/)
class VillainCreate(BaseModel):
	alias:str			=	Field(min_length = 1, max_length = 50)	# from 1 to 50 characters
	bounty:int			=	Field(ge = 0)							# ge = greater or equal: no negative bounty
	capture_status:CaptureStatus	=	'at_large'						# default value if it is not sent
	hunter_id:Optional[int]		=	None
	avatar:Optional[str]		=	None
	video:Optional[str]		=	None

	# Extra rule on alias, run after the type check: no text made only of spaces
	@field_validator('alias')
	@classmethod
	def check_alias(cls, v):
		return not_blank(v)

# Body of PATCH /api/supervillains/{villain_id}: every field is optional
class VillainUpdate(BaseModel):
	alias:Optional[str]			=	Field(default = None, min_length = 1, max_length = 50)
	bounty:Optional[int]			=	Field(default = None, ge = 0)
	capture_status:Optional[CaptureStatus]	=	None
	hunter_id:Optional[int]			=	None
	avatar:Optional[str]			=	None
	video:Optional[str]			=	None

	@field_validator('alias')
	@classmethod
	def check_alias(cls, v):
		return not_blank(v)

# Response of the villain routes (total_bounty is calculated, never stored)
class VillainOut(BaseModel):
	id:int
	alias:str
	bounty:int
	capture_status:CaptureStatus
	hunter_id:Optional[int] = None
	avatar:Optional[str] = None
	video:Optional[str] = None
	total_bounty:int

# Body of POST /api/misdeeds and PUT /api/misdeeds/{misdeed_id}
class MisdeedCreate(BaseModel):
	villain_id:int		=	Field(gt = 0)	# gt = greater than: ids start from 1
	description:str		=	Field(min_length = 1, max_length = 200)
	severity:Severity					# only low, medium or high
	bounty_bonus:int	=	Field(ge = 0)

	@field_validator('description')
	@classmethod
	def check_description(cls, v):
		return not_blank(v)

# Response of the misdeed routes
class MisdeedOut(BaseModel):
	id:int
	villain_id:int
	description:str
	severity:Severity
	bounty_bonus:int

# Body of POST /api/bounty_hunters
class HunterCreate(BaseModel):
	alias:str			=	Field(min_length = 1, max_length = 50)
	description:Optional[str]	=	None
	avatar:Optional[str]		=	None
	video:Optional[str]		=	None

	@field_validator('alias')
	@classmethod
	def check_alias(cls, v):
		return not_blank(v)

# Body of PATCH /api/bounty_hunters/{hunter_id}: every field is optional
class HunterUpdate(BaseModel):
	alias:Optional[str]		=	Field(default = None, min_length = 1, max_length = 50)
	description:Optional[str]	=	None
	avatar:Optional[str]		=	None
	video:Optional[str]		=	None

	@field_validator('alias')
	@classmethod
	def check_alias(cls, v):
		return not_blank(v)

# Response of the bounty hunter routes (earned is calculated, never stored)
class HunterOut(BaseModel):
	id:int
	alias:str
	description:Optional[str] = None
	avatar:Optional[str] = None
	video:Optional[str] = None
	earned:int

# Body of POST /auth/register
class UserCreate(BaseModel):
	username:str	=	Field(min_length = 3, max_length = 30)
	password:str	=	Field(min_length = 4, max_length = 100)

	@field_validator('username')
	@classmethod
	def check_username(cls, v):
		return not_blank(v)

# Response of POST /auth/register (the password fingerprint is never sent back)
class UserOut(BaseModel):
	id:int
	username:str
