'use strict';
const API_VILLAINS = './api/supervillains';
const API_MISDEEDS = './api/misdeeds';
const API_PRESETS = './api/presets/load';
const AVATAR_DIR = './static/img/avatars/';
const AVATAR_NONE = '🦹';
const STATUSES = ['at_large', 'captured'];
const SEVERITIES = ['low', 'medium', 'high'];
const STATUS_CLASS = { at_large: 'text-bg-danger', captured: 'text-bg-success' };
const SEVERITY_CLASS = { low: 'text-bg-info', medium: 'text-bg-warning', high: 'text-bg-danger' };
const $ = (selector) => document.querySelector(selector);

// Data loaded from the API: the table rows are built from these two lists
let villainsLst = [];
let misdeedsLst = [];

// ---------- HELPERS ----------

// Escape the text before putting it in innerHTML (a name like <b>x</b> stays plain text)
const escapeHtml = (text) => String(text)
	.replaceAll('&', '&amp;')
	.replaceAll('<', '&lt;')
	.replaceAll('>', '&gt;')
	.replaceAll('"', '&quot;')
	.replaceAll('\'', '&#39;');

// Return the item with the given id (or undefined)
const findById = (items, id) => {
	for (const item of items) {
		if (item.id === id) return item;
	}
	return undefined;
};

// Build the error text shown in the alert: FastAPI sends {"detail": "..."} or, for Pydantic, a list of errors
const errorMessage = (status, detail) => {
	if (typeof detail === 'string') return `HTTP ${status}: ${detail}`;
	let message = `HTTP ${status}:`;
	if (Array.isArray(detail)) {
		for (const error of detail) {
			message += `\n- ${error.loc[error.loc.length - 1]}: ${error.msg}`;
		}
	}
	return message;
};

// Perform a JSON HTTP request and throw on non-OK responses (204 has no body)
const requestJson = async (url, options = {}) => {
	const res = await fetch(url, options);
	if (!res.ok) {
		let detail = '';
		try {
			detail = (await res.json()).detail;
		} catch (err) {
			console.error('The error response is not JSON:', err);
		}
		throw new Error(errorMessage(res.status, detail));
	}
	if (res.status === 204) return null;
	return res.json();
};

// Build the fetch options of a request with a JSON body
const jsonOptions = (method, body) => ({
	method: method,
	headers: { 'Content-Type': 'application/json' },
	body: JSON.stringify(body)
});

// Build the <option> tags of a select from a list of values
const optionsHtml = (values, selected = '') => {
	let options = '';
	for (const value of values) {
		options += `<option value="${value}" ${value === selected ? 'selected' : ''}>${value.replace('_', ' ')}</option>`;
	}
	return options;
};

// Build the <option> tags with the supervillains (the selected one is an id)
const villainOptionsHtml = (selectedId = 0) => {
	if (villainsLst.length === 0) return '<option value="" disabled selected>(no supervillains)</option>';
	let options = '';
	for (const v of villainsLst) {
		options += `<option value="${v.id}" ${v.id === selectedId ? 'selected' : ''}>${escapeHtml(v.alias)}</option>`;
	}
	return options;
};

// Return the alias of a villain from its id
const villainAlias = (id) => {
	const v = findById(villainsLst, id);
	return v ? v.alias : '?';
};

// Image of the avatar, or an emoji when there is no avatar (or the file does not exist)
const avatarHtml = (avatar) => {
	if (!avatar) return AVATAR_NONE;
	return `<img class="avatar" src="${AVATAR_DIR}${encodeURIComponent(avatar)}" alt="${escapeHtml(avatar)}" onerror="this.replaceWith('${AVATAR_NONE}')" />`;
};

// Colored badge
const badgeHtml = (classes, value) => `<span class="badge ${classes[value]}">${escapeHtml(value.replace('_', ' '))}</span>`;

// ---------- UI: DRAW THE TABLES (same markup as templates/supervillains.html) ----------

// UI: one row of the supervillains table
const villainRow = (v) => `
	<tr id="villain_${v.id}">
		<td id="avatar_${v.id}" class="avatar-cell">${avatarHtml(v.avatar)}</td>
		<td id="alias_${v.id}">${escapeHtml(v.alias)}</td>
		<td id="bounty_${v.id}">${v.bounty}</td>
		<td id="total_${v.id}" class="total">${v.total_bounty}</td>
		<td id="status_${v.id}">${badgeHtml(STATUS_CLASS, v.capture_status)}</td>
		<td id="actions_${v.id}">
			<div class="btn-group" role="group">
				<button class="btn btn-outline-warning" onclick="editVillain(${v.id})">✏️</button>
				<button class="btn btn-outline-danger" onclick="removeVillain(${v.id})">🗑️</button>
			</div>
		</td>
	</tr>
`;

// UI: one row of the misdeeds table
const misdeedRow = (m) => `
	<tr id="misdeed_${m.id}">
		<td id="m_villain_${m.id}">${escapeHtml(villainAlias(m.villain_id))}</td>
		<td id="m_description_${m.id}">${escapeHtml(m.description)}</td>
		<td id="m_severity_${m.id}">${badgeHtml(SEVERITY_CLASS, m.severity)}</td>
		<td id="m_bonus_${m.id}">${m.bounty_bonus}</td>
		<td id="m_actions_${m.id}">
			<div class="btn-group" role="group">
				<button class="btn btn-outline-warning" onclick="editMisdeed(${m.id})">✏️</button>
				<button class="btn btn-outline-danger" onclick="removeMisdeed(${m.id})">🗑️</button>
			</div>
		</td>
	</tr>
`;

// UI: redraw both tables and the villain select of the quick-insert row
const showTables = () => {
	let villainRows = '';
	for (const v of villainsLst) villainRows += villainRow(v);
	$('#villainsLst').innerHTML = villainRows;

	let misdeedRows = '';
	for (const m of misdeedsLst) misdeedRows += misdeedRow(m);
	$('#misdeedsLst').innerHTML = misdeedRows;

	const selectedId = Number.parseInt($('#m_villain_X').value, 10);
	$('#m_villain_X').innerHTML = villainOptionsHtml(selectedId);
};

// READ: load supervillains (with total bounty) and misdeeds from the API, then redraw
const refresh = async () => {
	try {
		villainsLst = await requestJson(API_VILLAINS);
		misdeedsLst = await requestJson(API_MISDEEDS);
		showTables();
	} catch (err) {
		console.error('Failed to load data:', err);
		alert('Unable to load the data.\n' + err.message);
	}
};

// UI: reset the quick-insert rows
const eraseVillainForm = () => {
	for (const field of ['avatar', 'alias', 'bounty']) $(`#${field}_X`).value = '';
	$('#status_X').value = 'at_large';
};
const eraseMisdeedForm = () => {
	for (const field of ['description', 'bonus']) $(`#m_${field}_X`).value = '';
	$('#m_severity_X').value = 'low';
};

// ---------- SUPERVILLAINS ----------

// CREATE: add a new supervillain (the server validates the data and answers 422 if it is wrong)
const addVillain = async () => {
	const villain = {
		alias: $('#alias_X').value.trim(),
		bounty: Number.parseInt($('#bounty_X').value, 10),
		capture_status: $('#status_X').value,
		avatar: $('#avatar_X').value.trim()
	};
	try {
		await requestJson(API_VILLAINS, jsonOptions('POST', villain));
		eraseVillainForm();
		await refresh();
	} catch (err) {
		console.error('Failed to create the supervillain:', err);
		alert('Unable to add the supervillain.\n' + err.message);
	}
};

// UI: switch a supervillain row into inline edit mode
const editVillain = (id) => {
	const v = findById(villainsLst, id);
	$(`#avatar_${id}`).innerHTML = `<input id="edit_avatar_${id}" type="text" class="form-control" placeholder="(avatar file)" value="${escapeHtml(v.avatar ?? '')}" />`;
	$(`#alias_${id}`).innerHTML = `<input id="edit_alias_${id}" type="text" class="form-control" value="${escapeHtml(v.alias)}" />`;
	$(`#bounty_${id}`).innerHTML = `<input id="edit_bounty_${id}" type="number" min="0" class="form-control" value="${v.bounty}" />`;
	$(`#status_${id}`).innerHTML = `<select id="edit_status_${id}" class="form-select">${optionsHtml(STATUSES, v.capture_status)}</select>`;
	$(`#actions_${id}`).innerHTML = `
		<div class="btn-group" role="group">
			<button class="btn btn-outline-success" onclick="modifyVillain(${id})">✅</button>
			<button class="btn btn-outline-secondary" onclick="refresh()">✖️</button>
		</div>
	`;
};

// UPDATE: save the inline edit of a supervillain (PATCH)
const modifyVillain = async (id) => {
	const changes = {
		alias: $(`#edit_alias_${id}`).value.trim(),
		bounty: Number.parseInt($(`#edit_bounty_${id}`).value, 10),
		capture_status: $(`#edit_status_${id}`).value,
		avatar: $(`#edit_avatar_${id}`).value.trim()
	};
	try {
		await requestJson(`${API_VILLAINS}/${id}`, jsonOptions('PATCH', changes));
		await refresh();
	} catch (err) {
		console.error('Failed to update the supervillain:', err);
		alert('Unable to update the supervillain.\n' + err.message);
	}
};

// DELETE: remove a supervillain (the server answers 409 if it still has misdeeds)
const removeVillain = async (id) => {
	try {
		await requestJson(`${API_VILLAINS}/${id}`, { method: 'DELETE' });
		await refresh();
	} catch (err) {
		console.error('Failed to delete the supervillain:', err);
		alert('Unable to delete the supervillain.\n' + err.message);
	}
};

// ---------- MISDEEDS ----------

// CREATE: add a new misdeed
const addMisdeed = async () => {
	const misdeed = {
		villain_id: Number.parseInt($('#m_villain_X').value, 10),
		description: $('#m_description_X').value.trim(),
		severity: $('#m_severity_X').value,
		bounty_bonus: Number.parseInt($('#m_bonus_X').value, 10)
	};
	try {
		await requestJson(API_MISDEEDS, jsonOptions('POST', misdeed));
		eraseMisdeedForm();
		await refresh();
	} catch (err) {
		console.error('Failed to create the misdeed:', err);
		alert('Unable to add the misdeed.\n' + err.message);
	}
};

// UI: switch a misdeed row into inline edit mode
const editMisdeed = (id) => {
	const m = findById(misdeedsLst, id);
	$(`#m_villain_${id}`).innerHTML = `<select id="edit_m_villain_${id}" class="form-select">${villainOptionsHtml(m.villain_id)}</select>`;
	$(`#m_description_${id}`).innerHTML = `<input id="edit_m_description_${id}" type="text" class="form-control" value="${escapeHtml(m.description)}" />`;
	$(`#m_severity_${id}`).innerHTML = `<select id="edit_m_severity_${id}" class="form-select">${optionsHtml(SEVERITIES, m.severity)}</select>`;
	$(`#m_bonus_${id}`).innerHTML = `<input id="edit_m_bonus_${id}" type="number" min="0" class="form-control" value="${m.bounty_bonus}" />`;
	$(`#m_actions_${id}`).innerHTML = `
		<div class="btn-group" role="group">
			<button class="btn btn-outline-success" onclick="modifyMisdeed(${id})">✅</button>
			<button class="btn btn-outline-secondary" onclick="refresh()">✖️</button>
		</div>
	`;
};

// UPDATE: save the inline edit of a misdeed (PUT sends all the fields)
const modifyMisdeed = async (id) => {
	const misdeed = {
		villain_id: Number.parseInt($(`#edit_m_villain_${id}`).value, 10),
		description: $(`#edit_m_description_${id}`).value.trim(),
		severity: $(`#edit_m_severity_${id}`).value,
		bounty_bonus: Number.parseInt($(`#edit_m_bonus_${id}`).value, 10)
	};
	try {
		await requestJson(`${API_MISDEEDS}/${id}`, jsonOptions('PUT', misdeed));
		await refresh();
	} catch (err) {
		console.error('Failed to update the misdeed:', err);
		alert('Unable to update the misdeed.\n' + err.message);
	}
};

// DELETE: remove a misdeed
const removeMisdeed = async (id) => {
	try {
		await requestJson(`${API_MISDEEDS}/${id}`, { method: 'DELETE' });
		await refresh();
	} catch (err) {
		console.error('Failed to delete the misdeed:', err);
		alert('Unable to delete the misdeed.\n' + err.message);
	}
};

// ---------- PRESETS ----------

// LOAD: replace ALL the data with the predefined characters
const loadPresets = async () => {
	if (!confirm('Replace ALL the current data with the predefined characters?')) return;
	try {
		await requestJson(API_PRESETS, { method: 'POST' });
		await refresh();
	} catch (err) {
		console.error('Failed to load the predefined characters:', err);
		alert('Unable to load the predefined characters.\n' + err.message);
	}
};

// The page already contains the initial state (Jinja2): load the lists so that editing works
refresh();
