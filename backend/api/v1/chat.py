# backend/api/v1/chat.py
from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session
from typing import List, Dict
from datetime import datetime
import json

from ...config.database import get_db
from ...services.chat_service import ChatService
from ...schemas.chat import Message, MessageCreate, ChatHistoryRequest

router = APIRouter(prefix="/chat", tags=["chat"])

# In-memory storage for WebSocket connections (in production, use Redis)
active_connections: Dict[int, WebSocket] = {}

def get_chat_service(db: Session = Depends(get_db)):
    return ChatService(db)

@router.get("/messages", response_model=List[Message])
def get_chat_history(
    user1_id: int,
    user2_id: int,
    limit: int = 50,
    offset: int = 0,
    db: Session = Depends(get_db)
):
    """Get chat history between two users"""
    service = ChatService(db)
    messages = service.get_messages_between_users(user1_id, user2_id, limit, offset)
    
    # Mark messages as read
    service.mark_messages_as_read_between_users(user2_id, user1_id)
    
    return messages

@router.get("/messages/booking/{booking_id}", response_model=List[Message])
def get_booking_chat_history(booking_id: int, db: Session = Depends(get_db)):
    """Get chat history for a specific booking"""
    service = ChatService(db)
    return service.get_messages_for_booking(booking_id)

@router.post("/messages", response_model=Message)
def send_message(message: MessageCreate, db: Session = Depends(get_db)):
    """Send a new message"""
    service = ChatService(db)
    new_message = service.create_message(message)
    
    # Notify receiver if they're online
    if new_message.receiver_id in active_connections:
        try:
            await active_connections[new_message.receiver_id].send_text(
                json.dumps({
                    "type": "new_message",
                    "message": new_message.dict()
                })
            )
        except:
            pass  # Connection might be closed
    
    return new_message

@router.get("/unread-count/{user_id}")
def get_unread_count(user_id: int, db: Session = Depends(get_db)):
    """Get unread messages count for a user"""
    service = ChatService(db)
    count = service.get_unread_messages_count(user_id)
    return {"unread_count": count}

# WebSocket endpoint for real-time chat
@router.websocket("/ws/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: int):
    await websocket.accept()
    active_connections[user_id] = websocket
    
    try:
        while True:
            data = await websocket.receive_text()
            # Handle incoming messages
            message_data = json.loads(data)
            
            # Broadcast to other users or handle as needed
            # This is a basic implementation - in production, add proper message routing
            
    except WebSocketDisconnect:
        if user_id in active_connections:
            del active_connections[user_id]