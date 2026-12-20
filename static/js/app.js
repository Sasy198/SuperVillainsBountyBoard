'use strict';
const API_VILLAINS = './api/supervillains';
const API_MISDEEDS = './api/misdeeds';
const API_PRESETS = './api/presets/load';
const AVATAR_DIR = './static/img/avatars/';
const VIDEO_DIR = './static/video/';
const AVATAR_NONE = '🦹';
const STATUSES = ['at_large', 'captured'];
const SEVERITIES = ['low', 'medium', 'high'];
const STATUS_CLASS = { at_large: 'text-bg-danger', captured: 'text-bg-success' };
const SEVERITY_CLASS = { low: 'text-bg-info', medium: 'text-bg-warning', high: 'text-bg-danger' };
// Italian labels shown in the page for the values of status and severity
const LABELS = { at_large: 'latitante', captured: 'catturato', low: 'bassa', medium: 'media', high: 'alta' };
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
		options += `<option value="${value}" ${value === selected ? 'selected' : ''}>${LABELS[value]}</option>`;
	}
	return options;
};

// Build the <option> tags with the supervillains (the selected one is an id)
const villainOptionsHtml = (selectedId = 0) => {
	if (villainsLst.length === 0) return '<option value="" disabled selected>(nessun criminale)</option>';
	let options = '';
	for (const v of villainsLst) {
		options += `<option value="${v.id}" ${v.id === selectedId ? 'selected' : ''}>${v.id} - ${escapeHtml(v.alias)}</option>`;
	}
	return options;
};

// Return the alias of a villain from its id
const villainAlias = (id) => {
	const v = findById(villainsLst, id);
	return v ? v.alias : '?';
};

// Media of a card: the video clip (with the avatar as cover), else the avatar image, else an emoji
const mediaHtml = (v) => {
	if (v.video) {
		const poster = v.avatar ? `poster="${AVATAR_DIR}${encodeURIComponent(v.avatar)}"` : '';
		return `<video class="clip" src="${VIDEO_DIR}${encodeURIComponent(v.video)}" ${poster} controls preload="metadata" playsinline></video>`;
	}
	if (v.avatar) {
		return `<img class="clip" src="${AVATAR_DIR}${encodeURIComponent(v.avatar)}" alt="${escapeHtml(v.alias)}" onerror="this.replaceWith('${AVATAR_NONE}')" />`;
	}
	return `<div class="clip-empty">${AVATAR_NONE}</div>`;
};

// Number with thousands separator (7400 -> 7.400)
const formatNumber = (n) => n.toLocaleString('it-IT', { useGrouping: 'always' });

// Colored badge
const badgeHtml = (classes, value) => `<span class="badge ${classes[value]}">${LABELS[value]}</span>`;

// ---------- UI: DRAW THE TABLES (same markup as templates/supervillains.html) ----------

// UI: list of the misdeed descriptions of a villain, shown in its card
const villainMisdeedsHtml = (id) => {
	let items = '';
	for (const m of misdeedsLst) {
		if (m.villain_id === id) items += `<li>${escapeHtml(m.description)}</li>`;
	}
	return items;
};

// UI: content of a card body (alias, bounty, status, misdeeds, buttons)
const villainBodyHtml = (v) => `
	<span class="char-id">ID ${v.id}</span>
	<h3 class="char-alias">${escapeHtml(v.alias)}</h3>
	<div class="bounty-box">
		<span class="bounty-label">Taglia totale</span>
		<span class="bounty-total">${formatNumber(v.total_bounty)} 💰</span>
		<span class="bounty-base">di base ${formatNumber(v.bounty)}</span>
	</div>
	${badgeHtml(STATUS_CLASS, v.capture_status)}
	<ul class="char-misdeeds">${villainMisdeedsHtml(v.id)}</ul>
	<div class="btn-group mt-auto" role="group">
		<button class="btn btn-outline-warning" onclick="editVillain(${v.id})">✏️ Modifica</button>
		<button class="btn btn-outline-danger" onclick="removeVillain(${v.id})">🗑️ Elimina</button>
	</div>
`;

// UI: one card of a supervillain (same markup as templates/supervillains.html)
const villainCard = (v) => `
	<div class="col" id="villain_${v.id}">
		<article class="char-card ${v.capture_status}">
			<div class="char-media">
				${mediaHtml(v)}
				<span class="stamp">${v.capture_status === 'captured' ? 'Catturato' : 'Ricercato'}</span>
			</div>
			<div class="char-body" id="body_${v.id}">${villainBodyHtml(v)}</div>
		</article>
	</div>
`;

// UI: update the counters of the hero section
const showStats = () => {
	let atLarge = 0;
	let total = 0;
	for (const v of villainsLst) {
		if (v.capture_status === 'at_large') atLarge++;
		total += v.total_bounty;
	}
	$('#stat_villains').textContent = villainsLst.length;
	$('#stat_large').textContent = atLarge;
	$('#stat_total').textContent = formatNumber(total);
};

// UI: one row of the misdeeds table
const misdeedRow = (m) => `
	<tr id="misdeed_${m.id}">
		<td class="char-id">${m.id}</td>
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

// UI: redraw the cards, the misdeeds table, the villain select and the counters of the quick-insert row
const showTables = () => {
	let villainCards = '';
	for (const v of villainsLst) villainCards += villainCard(v);
	$('#villainsLst').innerHTML = villainCards;

	let misdeedRows = '';
	for (const m of misdeedsLst) misdeedRows += misdeedRow(m);
	$('#misdeedsLst').innerHTML = misdeedRows;

	const selectedId = Number.parseInt($('#m_villain_X').value, 10);
	$('#m_villain_X').innerHTML = villainOptionsHtml(selectedId);
	showStats();
};

// READ: load supervillains (with total bounty) and misdeeds from the API, then redraw
const refresh = async () => {
	try {
		villainsLst = await requestJson(API_VILLAINS);
		misdeedsLst = await requestJson(API_MISDEEDS);
		showTables();
	} catch (err) {
		console.error('Failed to load data:', err);
		alert('Impossibile caricare i dati.\n' + err.message);
	}
};

// UI: reset the quick-insert rows
const eraseVillainForm = () => {
	for (const field of ['avatar', 'video', 'alias', 'bounty']) $(`#${field}_X`).value = '';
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
		avatar: $('#avatar_X').value.trim(),
		video: $('#video_X').value.trim()
	};
	try {
		await requestJson(API_VILLAINS, jsonOptions('POST', villain));
		eraseVillainForm();
		await refresh();
	} catch (err) {
		console.error('Failed to create the supervillain:', err);
		alert('Impossibile aggiungere il criminale.\n' + err.message);
	}
};

// UI: switch a supervillain card into inline edit mode
const editVillain = (id) => {
	const v = findById(villainsLst, id);
	$(`#body_${id}`).innerHTML = `
		<input id="edit_alias_${id}" type="text" class="form-control form-control-lg" placeholder="Nome" value="${escapeHtml(v.alias)}" />
		<input id="edit_bounty_${id}" type="number" min="0" class="form-control" placeholder="Taglia" value="${v.bounty}" />
		<select id="edit_status_${id}" class="form-select">${optionsHtml(STATUSES, v.capture_status)}</select>
		<input id="edit_avatar_${id}" type="text" class="form-control" placeholder="File avatar" value="${escapeHtml(v.avatar ?? '')}" />
		<input id="edit_video_${id}" type="text" class="form-control" placeholder="File video" value="${escapeHtml(v.video ?? '')}" />
		<div class="btn-group mt-auto" role="group">
			<button class="btn btn-outline-success" onclick="modifyVillain(${id})">✅ Salva</button>
			<button class="btn btn-outline-secondary" onclick="refresh()">✖️ Annulla</button>
		</div>
	`;
};

// UPDATE: save the inline edit of a supervillain (PATCH)
const modifyVillain = async (id) => {
	const changes = {
		alias: $(`#edit_alias_${id}`).value.trim(),
		bounty: Number.parseInt($(`#edit_bounty_${id}`).value, 10),
		capture_status: $(`#edit_status_${id}`).value,
		avatar: $(`#edit_avatar_${id}`).value.trim(),
		video: $(`#edit_video_${id}`).value.trim()
	};
	try {
		await requestJson(`${API_VILLAINS}/${id}`, jsonOptions('PATCH', changes));
		await refresh();
	} catch (err) {
		console.error('Failed to update the supervillain:', err);
		alert('Impossibile modificare il criminale.\n' + err.message);
	}
};

// DELETE: remove a supervillain (the server answers 409 if it still has misdeeds)
const removeVillain = async (id) => {
	try {
		await requestJson(`${API_VILLAINS}/${id}`, { method: 'DELETE' });
		await refresh();
	} catch (err) {
		console.error('Failed to delete the supervillain:', err);
		alert('Impossibile eliminare il criminale.\n' + err.message);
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
		alert('Impossibile aggiungere la malefatta.\n' + err.message);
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
		alert('Impossibile modificare la malefatta.\n' + err.message);
	}
};

// DELETE: remove a misdeed
const removeMisdeed = async (id) => {
	try {
		await requestJson(`${API_MISDEEDS}/${id}`, { method: 'DELETE' });
		await refresh();
	} catch (err) {
		console.error('Failed to delete the misdeed:', err);
		alert('Impossibile eliminare la malefatta.\n' + err.message);
	}
};

// ---------- PRESETS ----------

// LOAD: replace ALL the data with the predefined characters
const loadPresets = async () => {
	if (!confirm('Sostituire TUTTI i dati attuali con i personaggi predefiniti?')) return;
	try {
		await requestJson(API_PRESETS, { method: 'POST' });
		await refresh();
	} catch (err) {
		console.error('Failed to load the predefined characters:', err);
		alert('Impossibile caricare i personaggi predefiniti.\n' + err.message);
	}
};

// UI: when a clip starts, pause all the other clips
document.addEventListener('play', (event) => {
	for (const video of document.querySelectorAll('video')) {
		if (video !== event.target) video.pause();
	}
}, true);

// The page already contains the initial state (Jinja2): load the lists so that editing works
refresh();
