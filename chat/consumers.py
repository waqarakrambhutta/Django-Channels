import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from .models import Message

class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        # In anonymous mode, we can trust the nickname from the session or URL
        # For simplicity, we'll assume the client sends it or it's in the scope
        self.other_username = self.scope['url_route']['kwargs']['username']
        
        # We'll get the current user's nickname from the query string or skip for now
        # Better: let the client send an "init" message or use a unique room
        
        # Let's use a simpler room naming for now, but we need the current user's nick
        # We can't easily get session in connect without more middleware, so we'll 
        # expect the client to send their nickname in the first message or URL
        
        await self.accept()

    async def disconnect(self, close_code):
        if hasattr(self, 'room_group_name'):
            await self.channel_layer.group_discard(
                self.room_group_name,
                self.channel_name
            )

    async def receive(self, text_data):
        data = json.loads(text_data)
        
        if data.get('type') == 'init':
            self.nickname = data['nickname']
            users = sorted([self.nickname, self.other_username])
            self.room_name = f"chat_{users[0]}_{users[1]}"
            self.room_group_name = f"chat_group_{self.room_name}"
            
            await self.channel_layer.group_add(
                self.room_group_name,
                self.channel_name
            )
            return

        message_content = data['message']
        sender = data.get('sender', self.nickname)
        
        # Save message to database
        await self.save_message(sender, message_content)

        # Broadcast message to room group
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'chat_message',
                'message': message_content,
                'sender': sender
            }
        )

    async def chat_message(self, event):
        message = event['message']
        sender = event['sender']

        await self.send(text_data=json.dumps({
            'message': message,
            'sender': sender
        }))

    @database_sync_to_async
    def save_message(self, sender, content):
        return Message.objects.create(
            sender=sender,
            receiver=self.other_username,
            content=content
        )