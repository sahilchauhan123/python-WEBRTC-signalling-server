# from fastapi import FastAPI, WebSocket
# import json

# app = FastAPI()


# @app.websocket("/ws")
# async def websocket_endpoint(websocket: WebSocket):
#     await websocket.accept()
#     while True:
#         data = await websocket.receive_text()
#         print(f"Raw received: {data}")
        
#         try:
#             data_json = json.loads(data)
#             event_type = data_json.get("type")
            
#             if event_type == "join":
#                 room = data_json.get("room")
#                 username = data_json.get("username")
#                 print(f"{username} joined {room}")
#                 await websocket.send_text(f"Welcome {username} to {room}")
            
#             elif event_type == "message":
#                 content = data_json.get("content")
#                 print(f"New message: {content}")
#                 await websocket.send_text(f"Server received message: {content}")
            
#             else:
#                 await websocket.send_text("Unknown event type")

#         except json.JSONDecodeError:
#             await websocket.send_text("Invalid JSON format")






# from fastapi import FastAPI, WebSocket
# from fastapi.middleware.cors import CORSMiddleware
# import json
# app = FastAPI()

# allUsers = {}

# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],  
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# @app.websocket("/ws")
# async def websocket_endpoint(websocket: WebSocket):
#     await websocket.accept()
#     while True:
#         await websocket.send_text(json.dumps(allUsers))
#         print("users sended ")
#         data = await websocket.receive_text()
#         data_json = json.loads(data)
#         event_type = data_json.get("type")

#         print(f"Received: {data}")
#         if event_type == 'message':  
#             print("in message")
#             await websocket.send_text(data)
#         if event_type == "username":
#             print("in username")
#             allUsers.append(data_json)
#             print("all users : ",allUsers)
#             # await websocket.send_text(allUsers)
#             await websocket.send_text(json.dumps(allUsers))
#         if event_type == "offer":
#             print("in offer")
#             await websocket.send_text()





# from fastapi import FastAPI, WebSocket, WebSocketDisconnect
# from fastapi.middleware.cors import CORSMiddleware
# import json

# app = FastAPI()

# # Dictionary to store active connections: {username: websocket}
# active_connections = {}

# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# @app.websocket("/ws")
# async def websocket_endpoint(websocket: WebSocket):
#     await websocket.accept()
#     username = None  # to identify this connection
#     try:
#         while True:
#             data = await websocket.receive_text()
#             data_json = json.loads(data)
#             event_type = data_json.get("type")

#             if event_type == "username":
#                 username = data_json.get("username")
#                 if username:
#                     active_connections[username] = websocket
#                     print( f"{username} connected.")
#                     await websocket.send_text(json.dumps({
#                         "type": "info",
#                         "message": f"{username} registered successfully."
#                     }))

#             elif event_type == "message":
#                 to_user = data_json.get("to")
#                 message = data_json.get("message")

#                 if to_user in active_connections:
#                     await active_connections[to_user].send_text(json.dumps({
#                         "type": "message",
#                         "from": username,
#                         "message": message
#                     }))
#                 else:
#                     await websocket.send_text(json.dumps({
#                         "type": "error",
#                         "message": f"User '{to_user}' not found."
#                     }))


#     except WebSocketDisconnect:
#         if username and username in active_connections:
#             del active_connections[username]
#             print(f"{username} disconnected.")




from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
import json
from typing import Dict


app = FastAPI()
# Dictionary to store active connections: {username: websocket}
active_connections = {}
all_users = []

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    username = None
    print("WebSocket connection established.")
    # await websocket.send_text("Welcome to server")
    
    try:
        while True:
            data = await websocket.receive_text()
            data_json = json.loads(data)
            event_type = data_json.get("type")
            # print(f"Received data: {data_json}")

            if event_type == "username":
                print("username received : ",data_json["userName"])
                username = data_json["userName"]

                if username:
                    active_connections[username] = websocket
                    await broadcast_userlist()
               
            elif event_type == "offer" or event_type == "answer" or event_type == "Icecandidate":
                print("${event_type} send : ",data_json["to"])
                to = data_json.get("to")
                username = data_json.get("from")
                await active_connections[to].send_text(json.dumps(data_json))

            # elif event_type == "answer":
            #     print("answer send : ",data_json["to"])
            #     to = data_json.get("to")
            #     await active_connections[to].send_text(json.dumps(data_json))


            # elif event_type == "Icecandidate":
            #     print("Icecandidate received from : ",data_json["from"])
            #     to = data_json.get("to")
            #     await active_connections[to].send_text(json.dumps(data_json))
    
    
    except WebSocketDisconnect:
        print("error in disconnect")
            

async def broadcast_userlist():
    userlist = {
        "type": "userlist",
        "users": list(active_connections.keys())
    }

    disconnected_users = []

    for username, ws in active_connections.items():
        try:
            await ws.send_text(json.dumps(userlist))  # send to each connected client
        except Exception as e:
            print(f"Error sending to {username}: {e}")
            disconnected_users.append(username)

    for username in disconnected_users:
        del active_connections[username]