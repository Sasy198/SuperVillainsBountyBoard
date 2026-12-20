from typing import Annotated
from fastapi import APIRouter, Path
from schemas import VillainCreate, VillainUpdate, VillainOut, MisdeedCreate, MisdeedOut
import storage

router = APIRouter(
	prefix = '/api'
)

# Path parameters: ids must be positive (id 0 or abc -> 422, valid but missing id -> 404)
VillainId = Annotated[int, Path(description = 'id of the villain', gt = 0)]
MisdeedId = Annotated[int, Path(description = 'id of the misdeed', gt = 0)]

# ---------- SUPERVILLAINS ----------

'''
# [READ] :: GET Method - all supervillains, each with its total bounty
GET http://127.0.0.1:8000/api/supervillains -> JSON Data
'''
@router.get('/supervillains', tags = ['supervillains'], response_model = list[VillainOut])
async def show_villains():
	return storage.get_villains()

'''
# [READ] :: GET Method - one supervillain with its total bounty (404 if the id does not exist)
GET http://127.0.0.1:8000/api/supervillains/1 -> JSON Data
'''
@router.get('/supervillains/{villain_id}', tags = ['supervillains'], response_model = VillainOut)
async def show_villain(villain_id:VillainId):
	return storage.get_villain(villain_id)

'''
# [CREATE] :: POST Method - add a new supervillain (201 Created)
POST http://127.0.0.1:8000/api/supervillains -> JSON Data
'''
@router.post('/supervillains', tags = ['supervillains'], status_code = 201, response_model = VillainOut)
async def add_villain(v:VillainCreate):
	return storage.create_villain(v.model_dump())

'''
# [UPDATE] :: PATCH Method - change only the fields sent (404 if the id does not exist)
PATCH http://127.0.0.1:8000/api/supervillains/1 -> JSON Data
'''
@router.patch('/supervillains/{villain_id}', tags = ['supervillains'], response_model = VillainOut)
async def modify_villain(v:VillainUpdate, villain_id:VillainId):
	return storage.update_villain(villain_id, v.model_dump(exclude_unset = True))

'''
# [DELETE] :: DELETE Method - remove a supervillain (204 No Content, 409 if it still has misdeeds)
DELETE http://127.0.0.1:8000/api/supervillains/1 -> no content
'''
@router.delete('/supervillains/{villain_id}', tags = ['supervillains'], status_code = 204)
async def delete_villain(villain_id:VillainId):
	storage.delete_villain(villain_id)

# ---------- MISDEEDS ----------

'''
# [READ] :: GET Method - all misdeeds
GET http://127.0.0.1:8000/api/misdeeds -> JSON Data
'''
@router.get('/misdeeds', tags = ['misdeeds'], response_model = list[MisdeedOut])
async def show_misdeeds():
	return storage.get_misdeeds()

'''
# [READ] :: GET Method - one misdeed (404 if the id does not exist)
GET http://127.0.0.1:8000/api/misdeeds/1 -> JSON Data
'''
@router.get('/misdeeds/{misdeed_id}', tags = ['misdeeds'], response_model = MisdeedOut)
async def show_misdeed(misdeed_id:MisdeedId):
	return storage.get_misdeed(misdeed_id)

'''
# [CREATE] :: POST Method - add a new misdeed (201 Created, 422 if villain_id does not exist)
POST http://127.0.0.1:8000/api/misdeeds -> JSON Data
'''
@router.post('/misdeeds', tags = ['misdeeds'], status_code = 201, response_model = MisdeedOut)
async def add_misdeed(m:MisdeedCreate):
	return storage.create_misdeed(m.model_dump())

'''
# [UPDATE] :: PUT Method - replace all the fields of a misdeed (404 if the id does not exist)
PUT http://127.0.0.1:8000/api/misdeeds/1 -> JSON Data
'''
@router.put('/misdeeds/{misdeed_id}', tags = ['misdeeds'], response_model = MisdeedOut)
async def modify_misdeed(m:MisdeedCreate, misdeed_id:MisdeedId):
	return storage.replace_misdeed(misdeed_id, m.model_dump())

'''
# [DELETE] :: DELETE Method - remove a misdeed (204 No Content)
DELETE http://127.0.0.1:8000/api/misdeeds/1 -> no content
'''
@router.delete('/misdeeds/{misdeed_id}', tags = ['misdeeds'], status_code = 204)
async def delete_misdeed(misdeed_id:MisdeedId):
	storage.delete_misdeed(misdeed_id)

# ---------- PRESETS ----------

'''
# [LOAD] :: POST Method - replace ALL data with the predefined characters
POST http://127.0.0.1:8000/api/presets/load -> JSON Data
'''
@router.post('/presets/load', tags = ['presets'])
async def load_presets():
	storage.load_presets()
	return {
		'message': 'personaggi predefiniti caricati',
		'success': True
	}
