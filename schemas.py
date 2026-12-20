from typing import Literal, Optional
from pydantic import BaseModel, Field, field_validator

# Allowed values for the two "choice" fields
CaptureStatus = Literal['at_large', 'captured']
Severity = Literal['low', 'medium', 'high']

# Avatar = plain file name of an image stored in static/img/avatars/
AVATAR_EXTENSIONS = ('.png', '.jpg', '.jpeg', '.webp', '.gif')

# Video = plain file name of a clip stored in static/video/
VIDEO_EXTENSIONS = ('.mp4', '.webm')

# Remove outer spaces and refuse empty text
def not_blank(v):
	v = v.strip()
	if v == '':
		raise ValueError('non può essere vuoto')
	return v

# Accept only a plain file name with an image extension (empty -> None)
def valid_avatar(v):
	if v is None:
		return None
	v = v.strip()
	if v == '':
		return None
	if '/' in v or '\\' in v or not v.lower().endswith(AVATAR_EXTENSIONS):
		raise ValueError('avatar deve essere un nome di file che finisce con ' + ', '.join(AVATAR_EXTENSIONS))
	return v

# Accept only a plain file name with a video extension (empty -> None)
def valid_video(v):
	if v is None:
		return None
	v = v.strip()
	if v == '':
		return None
	if '/' in v or '\\' in v or not v.lower().endswith(VIDEO_EXTENSIONS):
		raise ValueError('video deve essere un nome di file che finisce con ' + ', '.join(VIDEO_EXTENSIONS))
	return v

# Body of POST /api/supervillains
class VillainCreate(BaseModel):
	alias:str				=	Field(description = 'villain alias', min_length = 1, max_length = 50)
	bounty:int				=	Field(description = 'base bounty', ge = 0)

	capture_status:CaptureStatus	=	Field(description = 'capture status', default = 'at_large')
	avatar:Optional[str]		=	Field(description = 'image file name (optional)', default = None, max_length = 100)
	video:Optional[str]		=	Field(description = 'video file name (optional)', default = None, max_length = 100)

	@field_validator('alias')
	@classmethod
	def check_alias(cls, v):
		return not_blank(v)

	@field_validator('avatar')
	@classmethod
	def check_avatar(cls, v):
		return valid_avatar(v)

	@field_validator('video')
	@classmethod
	def check_video(cls, v):
		return valid_video(v)

# Body of PATCH /api/supervillains/{villain_id}: every field is optional
class VillainUpdate(BaseModel):
	alias:Optional[str]			=	Field(description = 'villain alias', default = None, min_length = 1, max_length = 50)
	bounty:Optional[int]			=	Field(description = 'base bounty', default = None, ge = 0)
	capture_status:Optional[CaptureStatus]	=	Field(description = 'capture status', default = None)
	avatar:Optional[str]			=	Field(description = 'image file name (optional)', default = None, max_length = 100)
	video:Optional[str]			=	Field(description = 'video file name (optional)', default = None, max_length = 100)

	# A field that is sent must not be null (omit it to leave it unchanged)
	@field_validator('bounty', 'capture_status')
	@classmethod
	def check_not_null(cls, v):
		if v is None:
			raise ValueError('non può essere null')
		return v

	@field_validator('alias')
	@classmethod
	def check_alias(cls, v):
		if v is None:
			raise ValueError('non può essere null')
		return not_blank(v)

	@field_validator('avatar')
	@classmethod
	def check_avatar(cls, v):
		return valid_avatar(v)

	@field_validator('video')
	@classmethod
	def check_video(cls, v):
		return valid_video(v)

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
	villain_id:int		=	Field(description = 'id of the villain', gt = 0)
	description:str		=	Field(description = 'what the villain did', min_length = 1, max_length = 200)
	severity:Severity	=	Field(description = 'severity')
	bounty_bonus:int	=	Field(description = 'bonus added to the bounty', ge = 0)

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
