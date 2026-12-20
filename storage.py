import json
import os
from fastapi import HTTPException

# Files live next to this module, whatever the current folder is
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, 'supervillains_board.json')
PRESETS_FILE = os.path.join(BASE_DIR, 'supervillains_presets.json')
# Users are in their own file, so loading the presets does not delete the accounts
USERS_FILE = os.path.join(BASE_DIR, 'users.json')

# Read the whole JSON file and return it as a dict
def load_data():
	with open(DATA_FILE, 'r', encoding = 'utf-8') as f:
		return json.load(f)

# Write the dict safely: temp file first, then replace the original in one step
def save_data(data, file = DATA_FILE):
	tmp_file = file + '.tmp'
	# newline = '\n' keeps LF line endings also on Windows
	with open(tmp_file, 'w', encoding = 'utf-8', newline = '\n') as f:
		json.dump(data, f, indent = '\t', ensure_ascii = False)
		f.write('\n')
	os.replace(tmp_file, file)

# Return the next free id of an entity and advance its counter (ids are never reused)
def next_id(data, entity):
	new_id = data['next_ids'][entity]
	data['next_ids'][entity] = new_id + 1
	return new_id

# Return the item with the given id, or None
def find_by_id(items, item_id):
	for item in items:
		if item['id'] == item_id:
			return item
	return None

# Return a copy of the villain with the calculated total_bounty
def with_total(data, villain):
	total = villain['bounty']
	for misdeed in data['misdeeds']:
		if misdeed['villain_id'] == villain['id']:
			total += misdeed['bounty_bonus']
	result = dict(villain)
	result['total_bounty'] = total
	return result

# Refuse a villain_id that does not exist (422)
def check_villain_exists(data, villain_id):
	if find_by_id(data['supervillains'], villain_id) is None:
		raise HTTPException(status_code = 422, detail = f'Il criminale con villain_id {villain_id} non esiste')

# ---------- SUPERVILLAINS ----------

# READ: all villains, each with its total bounty
def get_villains():
	data = load_data()
	result = []
	for villain in data['supervillains']:
		result.append(with_total(data, villain))
	return result

# READ: one villain with its total bounty (404 if missing)
def get_villain(villain_id):
	data = load_data()
	villain = find_by_id(data['supervillains'], villain_id)
	if villain is None:
		raise HTTPException(status_code = 404, detail = 'Criminale non trovato')
	return with_total(data, villain)

# CREATE: add a villain and return it
def create_villain(fields):
	data = load_data()
	villain = {'id': next_id(data, 'supervillains')}
	villain.update(fields)
	data['supervillains'].append(villain)
	save_data(data)
	return with_total(data, villain)

# UPDATE: change only the given fields (404 if missing, 422 if nothing to change)
def update_villain(villain_id, changes):
	data = load_data()
	villain = find_by_id(data['supervillains'], villain_id)
	if villain is None:
		raise HTTPException(status_code = 404, detail = 'Criminale non trovato')
	if not changes:
		raise HTTPException(status_code = 422, detail = 'Nessun campo da modificare')
	villain.update(changes)
	save_data(data)
	return with_total(data, villain)

# DELETE: refuse (409) if the villain still has misdeeds
def delete_villain(villain_id):
	data = load_data()
	villain = find_by_id(data['supervillains'], villain_id)
	if villain is None:
		raise HTTPException(status_code = 404, detail = 'Criminale non trovato')
	count = 0
	for misdeed in data['misdeeds']:
		if misdeed['villain_id'] == villain_id:
			count += 1
	if count > 0:
		raise HTTPException(status_code = 409, detail = f'Il criminale ha ancora {count} malefatta/e: eliminale prima')
	data['supervillains'].remove(villain)
	save_data(data)

# ---------- MISDEEDS ----------

# READ: all misdeeds
def get_misdeeds():
	return load_data()['misdeeds']

# READ: one misdeed (404 if missing)
def get_misdeed(misdeed_id):
	misdeed = find_by_id(load_data()['misdeeds'], misdeed_id)
	if misdeed is None:
		raise HTTPException(status_code = 404, detail = 'Malefatta non trovata')
	return misdeed

# CREATE: add a misdeed (422 if villain_id does not exist)
def create_misdeed(fields):
	data = load_data()
	check_villain_exists(data, fields['villain_id'])
	misdeed = {'id': next_id(data, 'misdeeds')}
	misdeed.update(fields)
	data['misdeeds'].append(misdeed)
	save_data(data)
	return misdeed

# UPDATE: replace all the fields of a misdeed (404 if missing, 422 if villain_id does not exist)
def replace_misdeed(misdeed_id, fields):
	data = load_data()
	misdeed = find_by_id(data['misdeeds'], misdeed_id)
	if misdeed is None:
		raise HTTPException(status_code = 404, detail = 'Malefatta non trovata')
	check_villain_exists(data, fields['villain_id'])
	misdeed.update(fields)
	save_data(data)
	return misdeed

# DELETE: remove a misdeed (404 if missing)
def delete_misdeed(misdeed_id):
	data = load_data()
	misdeed = find_by_id(data['misdeeds'], misdeed_id)
	if misdeed is None:
		raise HTTPException(status_code = 404, detail = 'Malefatta non trovata')
	data['misdeeds'].remove(misdeed)
	save_data(data)

# ---------- BOUNTY HUNTERS ----------

# READ: all bounty hunters
def get_hunters():
	return load_data()['bounty_hunters']

# READ: one bounty hunter (404 if missing)
def get_hunter(hunter_id):
	hunter = find_by_id(load_data()['bounty_hunters'], hunter_id)
	if hunter is None:
		raise HTTPException(status_code = 404, detail = 'Cacciatore non trovato')
	return hunter

# CREATE: add a bounty hunter and return it
def create_hunter(fields):
	data = load_data()
	hunter = {'id': next_id(data, 'bounty_hunters')}
	hunter.update(fields)
	data['bounty_hunters'].append(hunter)
	save_data(data)
	return hunter

# UPDATE: change only the given fields (404 if missing, 422 if nothing to change)
def update_hunter(hunter_id, changes):
	data = load_data()
	hunter = find_by_id(data['bounty_hunters'], hunter_id)
	if hunter is None:
		raise HTTPException(status_code = 404, detail = 'Cacciatore non trovato')
	if not changes:
		raise HTTPException(status_code = 422, detail = 'Nessun campo da modificare')
	hunter.update(changes)
	save_data(data)
	return hunter

# DELETE: remove a bounty hunter (404 if missing)
def delete_hunter(hunter_id):
	data = load_data()
	hunter = find_by_id(data['bounty_hunters'], hunter_id)
	if hunter is None:
		raise HTTPException(status_code = 404, detail = 'Cacciatore non trovato')
	data['bounty_hunters'].remove(hunter)
	save_data(data)

# ---------- PRESETS ----------

# Replace ALL current data with the predefined characters
def load_presets():
	with open(PRESETS_FILE, 'r', encoding = 'utf-8') as f:
		data = json.load(f)
	save_data(data)

# ---------- USERS ----------

# Read the users file (empty list the first time, when the file does not exist yet)
def load_users():
	if not os.path.exists(USERS_FILE):
		return {'users': [], 'next_id': 1}
	with open(USERS_FILE, 'r', encoding = 'utf-8') as f:
		return json.load(f)

# Return the user with the given username, or None
def get_user_by_name(username):
	for user in load_users()['users']:
		if user['username'] == username:
			return user
	return None

# Return the user with the given id, or None
def get_user_by_id(user_id):
	return find_by_id(load_users()['users'], user_id)

# CREATE: save a new user with the password fingerprint (never the password itself)
def create_user(username, secret):
	data = load_users()
	user = {'id': data['next_id'], 'username': username, 'secret': secret}
	data['next_id'] += 1
	data['users'].append(user)
	save_data(data, USERS_FILE)
	return user
