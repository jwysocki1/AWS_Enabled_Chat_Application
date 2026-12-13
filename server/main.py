from fastapi import (FastAPI, Request, WebSocket, WebSocketDisconnect, Response,
     Form)
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from typing import Annotated
import boto3
from boto3.dynamodb.conditions import Key
import json
import uuid
import html
from datetime import datetime, timezone

app = FastAPI()
dynamodb = boto3.resource('dynamodb', region_name="us-east-1")
templates = Jinja2Templates(directory="templates")
curr_users = {} # ID : WebSocket

userTable = dynamodb.Table('Project_UserTable')
chatTable = dynamodb.Table('Project_AllChats')
messageTable = dynamodb.Table('Project_AllMessages')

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
    
    chats = chatTable.query(KeyConditionExpression=Key("userID").eq(userID))
    print(chats["Items"], "step 1")

    chatIDs = []
    for item in chats["Items"]:
        otherUser = item["chatID"].split("-")
        if otherUser[0] == userID:
            otherUser = otherUser[1]
        else:
            otherUser = otherUser[0]
        chatIDs.append([item['chatID'], otherUser])

    return templates.TemplateResponse(
        request=request,
        name="chats.html",
        context={"UserID":userID, "IDs": chatIDs}
    )

@app.post("/chats/{userID}", response_class=HTMLResponse)
async def newChat(request: Request, userID: str, receiveUserID: Annotated[str, Form()]):
    newChatID = "-".join(sorted([userID, receiveUserID]))

    allUserChats = chatTable.query(KeyConditionExpression=Key("userID").eq(userID))
    print(allUserChats)
    listOfUserChats = allUserChats["Items"]
    print(listOfUserChats)
    isUser = userTable.query(KeyConditionExpression=Key("UserID").eq(receiveUserID))
    print(isUser)
    if isUser["Items"]:
        if newChatID in listOfUserChats:
            return RedirectResponse(url=f"/chatting/{userID}/{newChatID}", status_code=303)
        else:
            chatTable.put_item(Item={"userID": userID, "chatID": newChatID})
            chatTable.put_item(Item={"userID": receiveUserID, "chatID": newChatID})
            return RedirectResponse(url=f"/chatting/{userID}/{newChatID}", status_code=303)
    else:
        print("User does not exist.")

    return RedirectResponse(url=f"/chats/{userID}", status_code=303)

@app.get("/chatting/{userID}/{chatID}", response_class=HTMLResponse)
async def getMessages(request: Request, userID: str, chatID: str):
    messageItems = messageTable.query(KeyConditionExpression=Key("chatID").eq(chatID))
    messages = messageItems["Items"]

    return templates.TemplateResponse(
        request=request,
        name="liveChat.html",
        context={"UserID":userID, "ChatID":chatID, "Messages":messages}
    )

@app.websocket("/liveChat/{userID}/{chatID}")
async def chat_websocket(websocket: WebSocket, userID: str, chatID: str):
    await websocket.accept()
    curr_users.setdefault(chatID, {})[userID] = websocket

    try:
        while True:
            data = json.loads(await websocket.receive_text())
            sender = data["userID"]
            message = data["message"]

            now = datetime.now(timezone.utc).isoformat()
            messageTable.put_item(Item={
                "chatID": chatID,
                "sentAt": f"{now}#{uuid.uuid4().hex[:8]}",
                "senderID": sender,
                "message" : message
            })

            messageWithHTML = f"<p><strong>{html.escape(sender)}:</strong> {html.escape(message)}</p>"

            for otherWebsocket in curr_users.get(chatID, {}).values():
                await otherWebsocket.send_text(messageWithHTML)

            await websocket.send_text("<p>from server</p>")
    except WebSocketDisconnect:
        print("Disconnected")
        curr_users[chatID].pop(userID, None)