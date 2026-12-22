# storage.py: the only file that reads and writes the JSON files.
# The routes never open the files: they call these functions, which also answer 404, 409 and 422
import json							# read and write JSON files
import os							# os.replace for the safe save, os.path.exists to check a file
from fastapi import HTTPException	# stop the request and answer with an error code (404, 409, 422)

# Current data of the board (villains, misdeeds, hunters and the id counters)
DATA_FILE = 'supervillains_board.json'
# Predefined characters, copied over DATA_FILE by "load presets"
PRESETS_FILE = 'supervillains_presets.json'
# Users are in their own file, so loading the presets does not delete the accounts
USERS_FILE = 'users.json'

# Read a whole JSON file and return it as a dict
def load_data(file = DATA_FILE):
	with open(file, 'r', encoding = 'utf-8') as f:
		return json.load(f)

# Write the dict safely: temp file first, then replace the original in one step
def save_data(data, file = DATA_FILE):
	tmp_file = file + '.tmp'
	# newline = '\n' keeps LF line endings also on Windows
	with open(tmp_file, 'w', encoding = 'utf-8', newline = '\n') as f:
		json.dump(data, f, indent = '\t', ensure_ascii = False)
		f.write('\n')
	# If the program stops while writing, the original file is still whole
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

# Return the item with the given id, or answer 404 with the given message
def find_or_404(items, item_id, message):
	item = find_by_id(items, item_id)
	if item is None:
		raise HTTPException(status_code = 404, detail = message)
	return item

# Return a copy of the villain with the calculated total_bounty
def with_total(data, villain):
	total = villain['bounty']
	for misdeed in data['misdeeds']:
		if misdeed['villain_id'] == villain['id']:
			total += misdeed['bounty_bonus']
	# Copy: total_bounty goes in the answer but is never saved in the file
	result = dict(villain)
	result['total_bounty'] = total
	return result

# Return a copy of the hunter with the calculated earned: the total bounties of the villains it captured
def with_earned(data, hunter):
	earned = 0
	for villain in data['supervillains']:
		if villain['hunter_id'] == hunter['id']:
			earned += with_total(data, villain)['total_bounty']
	result = dict(hunter)
	result['earned'] = earned
	return result

# A villain at large has no hunter, a captured one must have an existing hunter (422)
def check_hunter(data, villain):
	if villain['capture_status'] == 'at_large':
		villain['hunter_id'] = None
	elif find_by_id(data['bounty_hunters'], villain['hunter_id']) is None:
		raise HTTPException(status_code = 422, detail = 'Un criminale catturato deve avere un cacciatore esistente')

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
	villain = find_or_404(data['supervillains'], villain_id, 'Criminale non trovato')
	return with_total(data, villain)

# CREATE: add a villain and return it
def create_villain(fields):
	data = load_data()
	villain = {'id': next_id(data, 'supervillains')}
	# Add the fields sent (alias, bounty...) after the id
	villain.update(fields)
	check_hunter(data, villain)
	data['supervillains'].append(villain)
	save_data(data)
	return with_total(data, villain)

# UPDATE: change only the given fields (404 if missing, 422 if nothing to change)
def update_villain(villain_id, changes):
	data = load_data()
	villain = find_or_404(data['supervillains'], villain_id, 'Criminale non trovato')
	if not changes:
		raise HTTPException(status_code = 422, detail = 'Nessun campo da modificare')
	# villain is the dict inside data: changing it changes data, which is then saved
	villain.update(changes)
	check_hunter(data, villain)
	save_data(data)
	return with_total(data, villain)

# DELETE: refuse (409) if the villain still has misdeeds
def delete_villain(villain_id):
	data = load_data()
	villain = find_or_404(data['supervillains'], villain_id, 'Criminale non trovato')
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
	return find_or_404(load_data()['misdeeds'], misdeed_id, 'Malefatta non trovata')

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
	misdeed = find_or_404(data['misdeeds'], misdeed_id, 'Malefatta non trovata')
	check_villain_exists(data, fields['villain_id'])
	misdeed.update(fields)
	save_data(data)
	return misdeed

# DELETE: remove a misdeed (404 if missing)
def delete_misdeed(misdeed_id):
	data = load_data()
	misdeed = find_or_404(data['misdeeds'], misdeed_id, 'Malefatta non trovata')
	data['misdeeds'].remove(misdeed)
	save_data(data)

# ---------- BOUNTY HUNTERS ----------

# READ: all bounty hunters, each with the bounties earned
def get_hunters():
	data = load_data()
	result = []
	for hunter in data['bounty_hunters']:
		result.append(with_earned(data, hunter))
	return result

# READ: one bounty hunter with the bounties earned (404 if missing)
def get_hunter(hunter_id):
	data = load_data()
	hunter = find_or_404(data['bounty_hunters'], hunter_id, 'Cacciatore non trovato')
	return with_earned(data, hunter)

# CREATE: add a bounty hunter and return it
def create_hunter(fields):
	data = load_data()
	hunter = {'id': next_id(data, 'bounty_hunters')}
	hunter.update(fields)
	data['bounty_hunters'].append(hunter)
	save_data(data)
	return with_earned(data, hunter)

# UPDATE: change only the given fields (404 if missing, 422 if nothing to change)
def update_hunter(hunter_id, changes):
	data = load_data()
	hunter = find_or_404(data['bounty_hunters'], hunter_id, 'Cacciatore non trovato')
	if not changes:
		raise HTTPException(status_code = 422, detail = 'Nessun campo da modificare')
	hunter.update(changes)
	save_data(data)
	return with_earned(data, hunter)

# DELETE: refuse (409) if the hunter captured a villain
def delete_hunter(hunter_id):
	data = load_data()
	hunter = find_or_404(data['bounty_hunters'], hunter_id, 'Cacciatore non trovato')
	for villain in data['supervillains']:
		if villain['hunter_id'] == hunter_id:
			raise HTTPException(status_code = 409, detail = f'Il cacciatore ha catturato {villain["alias"]}: non si può eliminare')
	data['bounty_hunters'].remove(hunter)
	save_data(data)

# ---------- PRESETS ----------

# Replace ALL current data with the predefined characters
def load_presets():
	# Read the presets file and write it over the data file
	save_data(load_data(PRESETS_FILE))

# ---------- USERS ----------

# Read the users file (empty list the first time, when the file does not exist yet)
def load_users():
	if not os.path.exists(USERS_FILE):
		return {'users': [], 'next_id': 1}
	return load_data(USERS_FILE)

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
