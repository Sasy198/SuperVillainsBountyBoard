# 💰 Supervillains Bounty Board

School project for **TPSIT** (Winter Break Project 2026/2027, project n. 9) by team **Bounty Bytes💰**.

A small web application to manage a board of *wanted* supervillains, shown as big cards with a playable video clip, the misdeeds they committed and the bounty on their heads, together with the bounty hunters chasing them. The total bounty of each supervillain is calculated from the base bounty plus the bonus of every misdeed.

The characters are parodies of Italian TV and TikTok personalities, always shown with an invented alias. All the misdeeds are invented, harmless jokes. The user interface and the data are in Italian; the code, the API and this README are in English.

## Team

| Member | Role |
|:--|:--|
| Salvatore | TeamLeader |
| Annarita | Member |
| Alessia | Member |
| Valentina | Member |
| Carmine | Member |

## Tech stack

- **Python 3** with **FastAPI** (REST API) and **Pydantic v2** (data validation)
- **Jinja2** templates for the HTML page
- **JavaScript** (`fetch()`) to call the API without reloading the page
- **Bootstrap 5.3.3** (CDN, dark theme)
- **JSON file** as persistent storage

## Repository structure

```text
SuperVillainsBountyBoard/
├── main.py                       # creates the FastAPI app, mounts /static, includes the routers
├── schemas.py                    # Pydantic models (request bodies and responses)
├── storage.py                    # reads and writes the JSON file (the only module that touches it)
├── supervillains_board.json      # current data
├── supervillains_presets.json    # predefined characters (copy used by "Load predefined characters")
├── requirements.txt
├── routers/
│   ├── api.py                    # REST API under /api
│   └── views.py                  # HTML pages
├── templates/
│   ├── base.html                 # common layout
│   └── supervillains.html        # the board page
└── static/
    ├── css/style.css
    ├── js/app.js                 # fetch() calls and table drawing
    ├── img/avatars/              # avatar images (file name stored in the "avatar" field)
    └── video/                    # character clips, playable in the page (file name stored in the "video" field)
```

## Data model

| Entity | Fields | Notes |
|:--|:--|:--|
| `supervillains` | `id`, `alias`, `bounty`, `capture_status` (`at_large` / `captured`), `avatar`, `video` | `total_bounty` is calculated on every read, never stored. `avatar` and `video` are plain file names (`.mp4` / `.webm` for videos) |
| `misdeeds` | `id`, `villain_id`, `description`, `severity` (`low` / `medium` / `high`), `bounty_bonus` | `villain_id` must belong to an existing supervillain |
| `bounty_hunters` | `id`, `alias`, `description`, `avatar`, `video` | third entity (bonus). `description`, `avatar` and `video` are optional |

IDs are progressive integers and are never reused (counters in `next_ids`).

## API endpoints

| Method | Endpoint | Description | Success | Errors |
|:--|:--|:--|:--|:--|
| GET | `/api/supervillains` | list of supervillains with their total bounty | 200 | |
| GET | `/api/supervillains/{villain_id}` | one supervillain with its total bounty | 200 | 404, 422 |
| POST | `/api/supervillains` | create a supervillain | 201 | 422 |
| PATCH | `/api/supervillains/{villain_id}` | change only the fields sent | 200 | 404, 422 |
| DELETE | `/api/supervillains/{villain_id}` | delete a supervillain | 204 | 404, 409 (it still has misdeeds) |
| GET | `/api/misdeeds` | list of misdeeds | 200 | |
| GET | `/api/misdeeds/{misdeed_id}` | one misdeed | 200 | 404, 422 |
| POST | `/api/misdeeds` | create a misdeed | 201 | 422 (also when `villain_id` does not exist) |
| PUT | `/api/misdeeds/{misdeed_id}` | replace all the fields of a misdeed | 200 | 404, 422 |
| DELETE | `/api/misdeeds/{misdeed_id}` | delete a misdeed | 204 | 404 |
| GET | `/api/bounty_hunters` | list of bounty hunters | 200 | |
| GET | `/api/bounty_hunters/{hunter_id}` | one bounty hunter | 200 | 404, 422 |
| POST | `/api/bounty_hunters` | create a bounty hunter | 201 | 422 |
| PATCH | `/api/bounty_hunters/{hunter_id}` | change only the fields sent | 200 | 404, 422 |
| DELETE | `/api/bounty_hunters/{hunter_id}` | delete a bounty hunter | 204 | 404 |
| POST | `/api/presets/load` | replace **all** data with the predefined characters | 200 | |

HTML pages: `GET /` redirects to `GET /supervillains`. The interactive API documentation (Swagger UI) is at `/docs`.

## Setup (first time only, Windows CMD)

```text
git clone https://github.com/Sasy198/SuperVillainsBountyBoard.git
cd SuperVillainsBountyBoard
python -m venv venv
venv\Scripts\activate.bat
pip install -r requirements.txt
```

## How to run the app

1. Open the project folder, click the address bar of the File Explorer, type `cmd` and press Enter: a Command Prompt opens inside the folder.
2. Activate the virtual environment:

	```text
	venv\Scripts\activate.bat
	```

3. Start the server:

	```text
	python main.py
	```

	The server is ready when the terminal shows `Application startup complete`.
4. Open <http://127.0.0.1:8000> in the browser for the board, or <http://127.0.0.1:8000/docs> for Swagger UI.
5. To stop the server, go back to the Command Prompt and press **Ctrl+C**.

The IDs are progressive (supervillains 1-10, misdeeds 1-13 and bounty hunters 1-4 with the predefined characters) and are returned by `GET /api/supervillains`, `GET /api/misdeeds` and `GET /api/bounty_hunters`.

## Come avviare l'app (italiano)

1. Apri la cartella del progetto, clicca sulla barra dell'indirizzo di Esplora file, scrivi `cmd` e premi Invio: si apre il Prompt dei comandi dentro la cartella.
2. Attiva l'ambiente virtuale:

	```text
	venv\Scripts\activate.bat
	```

3. Avvia il server:

	```text
	python main.py
	```

	Il server è pronto quando il terminale mostra `Application startup complete`.
4. Apri <http://127.0.0.1:8000> nel browser per la bacheca, oppure <http://127.0.0.1:8000/docs> per Swagger UI.
5. Per fermare il server, torna nel Prompt dei comandi e premi **Ctrl+C**.

Gli id sono progressivi (con i personaggi predefiniti: criminali da 1 a 10, malefatte da 1 a 13, cacciatori di taglie da 1 a 4) e li restituiscono `GET /api/supervillains`, `GET /api/misdeeds` e `GET /api/bounty_hunters`.

## JSON example

`POST /api/supervillains`

```json
{
	"alias": "Lady Stellare",
	"bounty": 6000,
	"capture_status": "at_large",
	"avatar": "lady_stellare.jpg",
	"video": "lady_stellare.mp4"
}
```

Response `201 Created`:

```json
{
	"id": 11,
	"alias": "Lady Stellare",
	"bounty": 6000,
	"capture_status": "at_large",
	"avatar": "lady_stellare.jpg",
	"video": "lady_stellare.mp4",
	"total_bounty": 6000
}
```

`POST /api/misdeeds`

```json
{
	"villain_id": 1,
	"description": "Ha detto «stellare» 47 volte in un minuto",
	"severity": "low",
	"bounty_bonus": 500
}
```

`PATCH /api/bounty_hunters/2` (only the fields sent are changed)

```json
{
	"description": "Cattura i criminali al grido di «Capra!»"
}
```

## Code style

- Tabs for indentation and LF line endings in every file (see `.editorconfig` and `.gitattributes`)
- Single quotes, short English comments on every function
- Modular structure: no business logic in `main.py`
