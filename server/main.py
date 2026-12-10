from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

app = FastAPI()
templates = Jinja2Templates(directory="templates")

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="login.html"
    )

@app.get("/chats", response_class=HTMLResponse)
async def getChats(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="chats.html"
    )

@app.get("/chatting", response_class=HTMLResponse)
async def getMessages(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="liveChat.html"
    )

@app.post("/chatting/", response_model=SentMessage)
async def sendMessage(request: Request):
    # do something
    return

@app.delete("/chatting/{messageID}", response_class=HTMLResponse)
async def deleteMessage(request: Request, messageId=messageID):
    # do something
    return