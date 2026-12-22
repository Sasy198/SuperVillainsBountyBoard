# main.py: the starting point. It creates the FastAPI app, connects its parts and starts the server
from uvicorn import run						# starts the web server
from fastapi import FastAPI					# creates the application
from fastapi.staticfiles import StaticFiles	# serves the files of the static folder
from routers import api, auth, views		# our three groups of routes

# The application: title and description are shown at the top of /docs
app = FastAPI(
	title = 'Supervillains Bounty Board',
	description = 'Team Bounty Bytes: API REST per i super-criminali e le loro malefatte'
)

# Every file in the static folder (CSS, JS, avatars, clips) is served at /static/...
app.mount(
	'/static',
	app = StaticFiles(directory = 'static'),
	name = 'static'
)

# Connect the three groups of routes: /auth (login), /api (JSON data), pages (HTML)
app.include_router(auth.router)
app.include_router(api.router)
app.include_router(views.router)

# Runs only with "python main.py": start Uvicorn on port 8000
if __name__ == '__main__':
	run(
		'main:app',			# file main.py, object app (a string, so reload can load it again)
		http = 'httptools',	# fast reader of the HTTP protocol
		host = '0.0.0.0',	# accept connections on every network card of the PC
		port = 8000,
		reload = True		# restart by itself when a file is saved
	)
