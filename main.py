from uvicorn import run
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from routers import api, auth, views

app = FastAPI(
	title = 'Supervillains Bounty Board',
	description = 'Team Bounty Bytes: API REST per i super-criminali e le loro malefatte'
)

app.mount(
	'/static',
	app = StaticFiles(directory = 'static'),
	name = 'static'
)

app.include_router(auth.router)
app.include_router(api.router)
app.include_router(views.router)

if __name__ == '__main__':
	run(
		'main:app',
		http = 'httptools',
		host = '0.0.0.0',
		port = 8000,
		reload = True
	)
