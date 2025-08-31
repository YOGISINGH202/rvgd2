# backend/api/v1/messages.py
from fastapi import APIRouter, Depends, HTTPException, Query, WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session
from typing import List, Optional, Dict
from datetime import datetime
import json
from ...models.message import Message
from ...schemas.message import MessageCreate, MessageUpdate, Message, MessageListResponse, MessageWithUsers
from ...services.message_service import MessageService
from ...config.database import get_db
from ...api.v1.auth import get_current_user
from ...models.user import User

router = APIRouter(prefix="/messages", tags=["messages"])

# WebSocket connection manager for real-time messaging
class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[int, WebSocket] = {}

    async def connect(self, websocket: WebSocket, user_id: int):
        await websocket.accept()
        self.active_connections[user_id] = websocket

    def disconnect(self, user_id: int):
        if user_id in self.active_connections:
            del self.active_connections[user_id]

    async def send_personal_message(self, message: str, user_id: int):
        if user_id in self.active_connections:
            await self.active_connections[user_id].send_text(message)

    async def broadcast(self, message: str):
        for connection in self.active_connections.values():
            await connection.send_text(message)

manager = ConnectionManager()

def get_message_service(db: Session = Depends(get_db)):
    return MessageService(db)

@router.get("/", response_model=MessageListResponse)
def get_messages(
    skip: int = 0,
    limit: int = 100,
    sender_id: Optional[int] = Query(None),
    receiver_id: Optional[int] = Query(None),
    booking_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get messages"""
    service = MessageService(db)
    
    if booking_id:
        messages = service.get_messages_for_booking(booking_id, skip=skip, limit=limit)
    elif sender_id and receiver_id:
        # Ensure current user is either sender or receiver
        if current_user.id not in [sender_id, receiver_id]:
            raise HTTPException(status_code=403, detail="Not authorized to view these messages")
        messages = service.get_messages_between_users(sender_id, receiver_id, skip=skip, limit=limit)
    else:
        raise HTTPException(status_code=400, detail="Either booking_id or both sender_id and receiver_id required")
    
    total = len(messages)
    return MessageListResponse(messages=messages, total=total)

@router.post("/", response_model=Message)
def create_message(
    message: MessageCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new message"""
    service = MessageService(db)
    
    try:
        created_message = service.create_message(message, current_user.id)
        
        # Send real-time notification if receiver is online
        message_dict = {
            "type": "new_message",
            "message": {
                "id": created_message.id,
                "sender_id": created_message.sender_id,
                "receiver_id": created_message.receiver_id,
                "content": created_message.content,
                "created_at": created_message.created_at.isoformat()
            }
        }
        
        # This would be handled by WebSocket in real implementation
        # For now, we'll just return the message
        
        return created_message
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.put("/{message_id}", response_model=Message)
def update_message(
    message_id: int,
    message_update: MessageUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update message"""
    service = MessageService(db)
    existing_message = service.get_message_by_id(message_id)
    
    if not existing_message:
        raise HTTPException(status_code=404, detail="Message not found")
        
    # Only sender can update their message
    if existing_message.sender_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to update this message")
        
    try:
        updated_message = service.update_message(message_id, message_update)
        return updated_message
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/{message_id}/read")
def mark_message_as_read(
    message_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Mark message as read"""
    service = MessageService(db)
    message = service.get_message_by_id(message_id)
    
    if not message:
        raise HTTPException(status_code=404, detail="Message not found")
        
    # Only receiver can mark as read
    if message.receiver_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to mark this message as read")
        
    try:
        read_message = service.mark_message_as_read(message_id)
        return {"message": "Message marked as read", "message_id": read_message.id}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/unread-count")
def get_unread_messages_count(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get count of unread messages"""
    service = MessageService(db)
    count = service.get_unread_messages_count(current_user.id)
    return {"unread_count": count}

@router.websocket("/ws/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: int, db: Session = Depends(get_db)):
    """WebSocket endpoint for real-time messaging"""
    # In a real implementation, you would authenticate the user
    # For now, we'll accept the connection
    
    await manager.connect(websocket, user_id)
    try:
        while True:
            data = await websocket.receive_text()
            # Process incoming message
            message_data = json.loads(data)
            
            # Save message to database
            service = MessageService(db)
            try:
                message_create = MessageCreate(**message_data)
                created_message = service.create_message(message_create, user_id)
                
                # Broadcast to receiver if online
                message_response = {
                    "type": "new_message",
                    "message": {
                        "id": created_message.id,
                        "sender_id": created_message.sender_id,
                        "receiver_id": created_message.receiver_id,
                        "content": created_message.content,
                        "created_at": created_message.created_at.isoformat()
                    }
                }
                
                await manager.send_personal_message(json.dumps(message_response), created_message.receiver_id)
                
            except Exception as e:
                await websocket.send_text(json.dumps({"error": str(e)}))
                
    except WebSocketDisconnect:
        manager.disconnect(user_id)