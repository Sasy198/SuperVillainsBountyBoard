# routers/api.py: the REST routes under /api. They answer in JSON.
# Each route receives the data already checked by schemas.py and calls a function of storage.py
from fastapi import APIRouter, Depends	# group of routes, run the token check before a route
from auth import get_current_user		# our token check
# Our Pydantic models: Create/Update check the data received, Out gives the shape of the answer
from schemas import VillainCreate, VillainUpdate, VillainOut, MisdeedCreate, MisdeedOut, HunterCreate, HunterUpdate, HunterOut
import storage							# read and save the data

router = APIRouter(
	prefix = '/api'
)

# model_dump() turns the Pydantic object into a dict, the form saved in the JSON file.
# GET routes are public, every route that changes data has user = Depends(get_current_user): without a valid token -> 401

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
async def show_villain(villain_id:int):
	return storage.get_villain(villain_id)

'''
# [CREATE] :: POST Method - add a new supervillain (201 Created)
POST http://127.0.0.1:8000/api/supervillains -> JSON Data
'''
@router.post('/supervillains', tags = ['supervillains'], status_code = 201, response_model = VillainOut)
async def add_villain(v:VillainCreate, user = Depends(get_current_user)):
	return storage.create_villain(v.model_dump())

'''
# [UPDATE] :: PATCH Method - change only the fields sent, null fields are ignored (404 if the id does not exist)
PATCH http://127.0.0.1:8000/api/supervillains/1 -> JSON Data
'''
@router.patch('/supervillains/{villain_id}', tags = ['supervillains'], response_model = VillainOut)
async def modify_villain(v:VillainUpdate, villain_id:int, user = Depends(get_current_user)):
	return storage.update_villain(villain_id, v.model_dump(exclude_none = True))

'''
# [DELETE] :: DELETE Method - remove a supervillain (204 No Content, 409 if it still has misdeeds)
DELETE http://127.0.0.1:8000/api/supervillains/1 -> no content
'''
@router.delete('/supervillains/{villain_id}', tags = ['supervillains'], status_code = 204)
async def delete_villain(villain_id:int, user = Depends(get_current_user)):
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
async def show_misdeed(misdeed_id:int):
	return storage.get_misdeed(misdeed_id)

'''
# [CREATE] :: POST Method - add a new misdeed (201 Created, 422 if villain_id does not exist)
POST http://127.0.0.1:8000/api/misdeeds -> JSON Data
'''
@router.post('/misdeeds', tags = ['misdeeds'], status_code = 201, response_model = MisdeedOut)
async def add_misdeed(m:MisdeedCreate, user = Depends(get_current_user)):
	return storage.create_misdeed(m.model_dump())

'''
# [UPDATE] :: PUT Method - replace all the fields of a misdeed (404 if the id does not exist)
PUT http://127.0.0.1:8000/api/misdeeds/1 -> JSON Data
'''
@router.put('/misdeeds/{misdeed_id}', tags = ['misdeeds'], response_model = MisdeedOut)
async def modify_misdeed(m:MisdeedCreate, misdeed_id:int, user = Depends(get_current_user)):
	return storage.replace_misdeed(misdeed_id, m.model_dump())

'''
# [DELETE] :: DELETE Method - remove a misdeed (204 No Content)
DELETE http://127.0.0.1:8000/api/misdeeds/1 -> no content
'''
@router.delete('/misdeeds/{misdeed_id}', tags = ['misdeeds'], status_code = 204)
async def delete_misdeed(misdeed_id:int, user = Depends(get_current_user)):
	storage.delete_misdeed(misdeed_id)

# ---------- BOUNTY HUNTERS ----------

'''
# [READ] :: GET Method - all bounty hunters, each with the bounties earned
GET http://127.0.0.1:8000/api/bounty_hunters -> JSON Data
'''
@router.get('/bounty_hunters', tags = ['bounty_hunters'], response_model = list[HunterOut])
async def show_hunters():
	return storage.get_hunters()

'''
# [READ] :: GET Method - one bounty hunter (404 if the id does not exist)
GET http://127.0.0.1:8000/api/bounty_hunters/1 -> JSON Data
'''
@router.get('/bounty_hunters/{hunter_id}', tags = ['bounty_hunters'], response_model = HunterOut)
async def show_hunter(hunter_id:int):
	return storage.get_hunter(hunter_id)

'''
# [CREATE] :: POST Method - add a new bounty hunter (201 Created)
POST http://127.0.0.1:8000/api/bounty_hunters -> JSON Data
'''
@router.post('/bounty_hunters', tags = ['bounty_hunters'], status_code = 201, response_model = HunterOut)
async def add_hunter(h:HunterCreate, user = Depends(get_current_user)):
	return storage.create_hunter(h.model_dump())

'''
# [UPDATE] :: PATCH Method - change only the fields sent, null fields are ignored (404 if the id does not exist)
PATCH http://127.0.0.1:8000/api/bounty_hunters/1 -> JSON Data
'''
@router.patch('/bounty_hunters/{hunter_id}', tags = ['bounty_hunters'], response_model = HunterOut)
async def modify_hunter(h:HunterUpdate, hunter_id:int, user = Depends(get_current_user)):
	return storage.update_hunter(hunter_id, h.model_dump(exclude_none = True))

'''
# [DELETE] :: DELETE Method - remove a bounty hunter (204 No Content, 409 if it captured a villain)
DELETE http://127.0.0.1:8000/api/bounty_hunters/1 -> no content
'''
@router.delete('/bounty_hunters/{hunter_id}', tags = ['bounty_hunters'], status_code = 204)
async def delete_hunter(hunter_id:int, user = Depends(get_current_user)):
	storage.delete_hunter(hunter_id)

# ---------- PRESETS ----------

'''
# [LOAD] :: POST Method - replace ALL data with the predefined characters
POST http://127.0.0.1:8000/api/presets/load -> JSON Data
'''
@router.post('/presets/load', tags = ['presets'])
async def load_presets(user = Depends(get_current_user)):
	storage.load_presets()
	return {
		'message': 'personaggi predefiniti caricati',
		'success': True
	}
