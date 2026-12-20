from typing import Literal, Optional
from pydantic import BaseModel, Field

# Allowed values for the two "choice" fields
CaptureStatus = Literal['at_large', 'captured']
Severity = Literal['low', 'medium', 'high']

# Body of POST /api/supervillains (avatar and video are file names in static/img/avatars/ and static/video/)
class VillainCreate(BaseModel):
	alias:str			=	Field(min_length = 1, max_length = 50)
	bounty:int			=	Field(ge = 0)
	capture_status:CaptureStatus	=	'at_large'
	avatar:Optional[str]		=	None
	video:Optional[str]		=	None

# Body of PATCH /api/supervillains/{villain_id}: every field is optional
class VillainUpdate(BaseModel):
	alias:Optional[str]			=	Field(default = None, min_length = 1, max_length = 50)
	bounty:Optional[int]			=	Field(default = None, ge = 0)
	capture_status:Optional[CaptureStatus]	=	None
	avatar:Optional[str]			=	None
	video:Optional[str]			=	None

# Response of the villain routes (total_bounty is calculated, never stored)
class VillainOut(BaseModel):
	id:int
	alias:str
	bounty:int
	capture_status:CaptureStatus
	avatar:Optional[str] = None
	video:Optional[str] = None
	total_bounty:int

# Body of POST /api/misdeeds and PUT /api/misdeeds/{misdeed_id}
class MisdeedCreate(BaseModel):
	villain_id:int		=	Field(gt = 0)
	description:str		=	Field(min_length = 1, max_length = 200)
	severity:Severity
	bounty_bonus:int	=	Field(ge = 0)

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

# Body of PATCH /api/bounty_hunters/{hunter_id}: every field is optional
class HunterUpdate(BaseModel):
	alias:Optional[str]		=	Field(default = None, min_length = 1, max_length = 50)
	description:Optional[str]	=	None
	avatar:Optional[str]		=	None
	video:Optional[str]		=	None

# Response of the bounty hunter routes
class HunterOut(BaseModel):
	id:int
	alias:str
	description:Optional[str] = None
	avatar:Optional[str] = None
	video:Optional[str] = None

# Body of POST /auth/register
class UserCreate(BaseModel):
	username:str	=	Field(min_length = 3, max_length = 30)
	password:str	=	Field(min_length = 4, max_length = 100)

# Response of POST /auth/register (the password fingerprint is never sent back)
class UserOut(BaseModel):
	id:int
	username:str
