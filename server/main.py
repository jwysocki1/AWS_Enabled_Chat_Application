from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect, Response, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from typing import Annotated
from pathlib import Path

app = FastAPI()
templates = Jinja2Templates(directory="templates")
curr_users = {} # ID : WebSocket

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="login.html"
    )

@app.post('/', response_class=HTMLResponse)
async def index(request: Request,
            userID : Annotated[str, Form()],
            password: Annotated[str, Form()]):
    redirect = RedirectResponse(url="/chats", status_code=303)
    redirect.set_cookie(key="userID", value=userID)
    return redirect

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

@app.post("/chatting/")
async def sendMessage(request: Request):
    # do something
    return

@app.delete("/chatting/{messageID}", response_class=HTMLResponse)
async def deleteMessage(request: Request, messageID : str):
    # do something
    return

@app.websocket("/liveChat/{userID}")
async def chat_websocket(websocket: WebSocket, userID: str):
    await websocket.accept()
    curr_users[userID] = websocket
    try:
        while True:
            message = await websocket.receive_text()
            print(message)

            await websocket.send_text("<p>from server</p>")
    except WebSocketDisconnect:
        print("Disconnected")
        del curr_users[userID]