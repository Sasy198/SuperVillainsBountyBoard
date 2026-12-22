# routers/views.py: the HTML pages, built on the server with Jinja2
from fastapi import APIRouter, Request						# group of routes, the browser request (Jinja2 needs it)
from fastapi.responses import HTMLResponse, RedirectResponse	# answer with an HTML page, send the browser to another address
from fastapi.templating import Jinja2Templates				# fills the HTML templates with the data
import storage												# the data to show in the page

router = APIRouter()

# The HTML templates are in the templates folder
templates = Jinja2Templates (
	directory = 'templates'
)

'''
# Home: redirect to the supervillains page
GET http://127.0.0.1:8000/ -> redirect to /supervillains
'''
@router.get('/')
async def home():
	return RedirectResponse('/supervillains')

'''
# Supervillains page: the initial state is rendered by Jinja2, then app.js updates it with fetch()
GET http://127.0.0.1:8000/supervillains -> HTML page
'''
@router.get('/supervillains', response_class = HTMLResponse)
async def supervillains_page(req:Request):
	villains = storage.get_villains()
	# villain id -> alias, to show the villain name in the misdeeds table
	names = {}
	for villain in villains:
		names[villain['id']] = villain['alias']
	# Fill supervillains.html with the data: the page arrives already full
	return templates.TemplateResponse(
		req,
		'supervillains.html', {
			'villains': villains,
			'misdeeds': storage.get_misdeeds(),
			'hunters': storage.get_hunters(),
			'names': names
		}
	)
