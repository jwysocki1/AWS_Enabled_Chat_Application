from fastapi import (FastAPI, Request, WebSocket, WebSocketDisconnect, Response,
     Form)
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from typing import Annotated
import boto3
from boto3.dynamodb.conditions import Key
import json

app = FastAPI()
dynamodb = boto3.resource('dynamodb', region_name="us-east-1")
templates = Jinja2Templates(directory="templates")
curr_users = {} # ID : WebSocket

#table1 = dynamodb.Table('')
#table2 = dynamodb.Table('')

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
    redirect = RedirectResponse(url=f"/chats/{userID}", status_code=303)
    redirect.set_cookie(key="userID", value=userID)
    return redirect

@app.get("/chats/{userID}", response_class=HTMLResponse)
async def getChats(request: Request, userID : str):
    print(userID)
    return templates.TemplateResponse(
        request=request,
        name="chats.html",
        context={"UserID":userID}
    )

@app.post("/chats/{userID}", response_class=HTMLResponse)
async def newChat(request: Request, userID: str, receiveUserID: Annotated[str, Form()]):
    return RedirectResponse(url=f"/chats/{userID}", status_code=303)

@app.get("/chatting/{userID}/{chatID}", response_class=HTMLResponse)
async def getMessages(request: Request, userID: str, chatID: str):
    return templates.TemplateResponse(
        request=request,
        name="liveChat.html",
        context={"UserID":userID, "ChatID":chatID}
    )

@app.websocket("/liveChat/{userID}/{chatID}")
async def chat_websocket(websocket: WebSocket, userID: str):
    await websocket.accept()
    curr_users[userID] = websocket
    try:
        while True:
            data = json.loads(await websocket.receive_text())
            sender = data["userID"]
            message = data["message"]
            print(message)

            

            await websocket.send_text("<p>from server</p>")
    except WebSocketDisconnect:
        print("Disconnected")
        del curr_users[userID]