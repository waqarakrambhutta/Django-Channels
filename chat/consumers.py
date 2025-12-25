# chat/consumers.py
import json
import pprint

from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async

from .models import ChatRoom, Message
from urllib.parse import parse_qs


class ChatConsumer(AsyncWebsocketConsumer):
    @database_sync_to_async
    def get_messages(self,room_name):
        return list(
            Message.objects.filter(room__name=room_name)
                .order_by("timestamp")
                .values("content", "timestamp")
        )
    
    async def connect(self):
        token = parse_qs(self.scope["query_string"].decode()).get("token")
        
        # print("This is token: ", token)
        formatted_scope = pprint.pformat(self.scope, indent=4)
        # print(f"This is scope:\n{formatted_scope}")
        
        user = self.scope["user"]

        if user.is_authenticated:
            print("✅ Authenticated user:", user.username)
        else:
            print("❌ Anonymous user")
        
        
        self.room_name = self.scope["url_route"]["kwargs"]["room_name"]
        self.room_group_name = f"chat_{self.room_name}"

        await self.channel_layer.group_add(self.room_group_name, self.channel_name)

        await self.accept()
        
        messages = await self.get_messages(self.room_name)
        
        for message in messages:
            await self.send(text_data=json.dumps({
                "message":message["content"],
                "timestamp": message["timestamp"].strftime("%H:%H")
            }))

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.room_group_name, self.channel_name)
        
    @database_sync_to_async
    def save_message(self, room_name, message):
        room, _ = ChatRoom.objects.get_or_create(name = room_name)
        Message.objects.create(
            room = room,
            content = message
        )

    async def receive(self, text_data):
        text_data_json = json.loads(text_data)
        message = text_data_json["message"]
        room_name = self.room_name
        
        await self.save_message(room_name, message)

        await self.channel_layer.group_send(
            self.room_group_name, {"type": "chat.message", "message": message}
        )

    # Receive message from room group
    async def chat_message(self, event):
        message = event["message"]

        # Send message to WebSocket
        await self.send(text_data=json.dumps({"message": message}))
        
        
"""
Scope of the Channel Request.
{   
    'asgi': {'version': '3.0'},
    'client': ['127.0.0.1', 37944],
    'cookies': {   '__clerk_db_jwt': 'dvb_36zWdVtpRg44VAymSXpCoN2mtVt',
                   '__clerk_db_jwt_6BrvHZzA': 'dvb_36zWdVtpRg44VAymSXpCoN2mtVt',
                   '__client_uat': '1766010396',
                   '__client_uat_6BrvHZzA': '1766010396',
                   '__session': 'eyJhbGciOiJSUzI1NiIsImNhdCI6ImNsX0I3ZDRQRDExMUFBQSIsImtpZCI6Imluc18yd2l4VEVtb2Zob3ZrMUdGbkhBNVp5bHhiQzAiLCJ0eXAiOiJKV1QifQ.eyJhenAiOiJodHRwOi8vbG9jYWxob3N0OjUxNzMiLCJleHAiOjE3NjYwMTYwOTUsImZ2YSI6WzkzLC0xXSwiaWF0IjoxNzY2MDE2MDM1LCJpc3MiOiJodHRwczovL3N0aWxsLXRpY2stNjAuY2xlcmsuYWNjb3VudHMuZGV2IiwibmJmIjoxNzY2MDE2MDI1LCJzaWQiOiJzZXNzXzM2elhWSUJRbm9qRlYwYXUzN1V4U1RFY3VjdCIsInN0cyI6ImFjdGl2ZSIsInN1YiI6InVzZXJfMndreTZVQ1dTWUNMVEplY0NRWGlUQWZPbFRFIiwidiI6Mn0.Kodrj8gT9kuajp1Dr4pFH1m28k5logANOGWP3j-RWzQKN_buZnsQmVWcc3dxWYHL42dtqBJxrLjTSPDdv5VTYe0EMipNl65bQl1QSr-puCge8Vm9Qcsrjo4AAj4qi3qKAuhsNAgRuWRy091avBcnirC5uV5mtX08bpW-aWxbF3wpGryJcTX72fQmB3_T-6GtvBFnAG6e6A-vxLFCBhZYwAftq0N3gDUzsK_WBpB8kiaZDOKqWrdOIKh8EMsgZphpFjAFN6rLdU1EdimfzeHzDnlOSJw4n_x4cCzmu6kq3jjLcYIW7hdVFE50lc3I3BhzSsIY21sMyzbsH6K_x2oDZQ',
                   '__session_6BrvHZzA': 'eyJhbGciOiJSUzI1NiIsImNhdCI6ImNsX0I3ZDRQRDExMUFBQSIsImtpZCI6Imluc18yd2l4VEVtb2Zob3ZrMUdGbkhBNVp5bHhiQzAiLCJ0eXAiOiJKV1QifQ.eyJhenAiOiJodHRwOi8vbG9jYWxob3N0OjUxNzMiLCJleHAiOjE3NjYwMTYwOTUsImZ2YSI6WzkzLC0xXSwiaWF0IjoxNzY2MDE2MDM1LCJpc3MiOiJodHRwczovL3N0aWxsLXRpY2stNjAuY2xlcmsuYWNjb3VudHMuZGV2IiwibmJmIjoxNzY2MDE2MDI1LCJzaWQiOiJzZXNzXzM2elhWSUJRbm9qRlYwYXUzN1V4U1RFY3VjdCIsInN0cyI6ImFjdGl2ZSIsInN1YiI6InVzZXJfMndreTZVQ1dTWUNMVEplY0NRWGlUQWZPbFRFIiwidiI6Mn0.Kodrj8gT9kuajp1Dr4pFH1m28k5logANOGWP3j-RWzQKN_buZnsQmVWcc3dxWYHL42dtqBJxrLjTSPDdv5VTYe0EMipNl65bQl1QSr-puCge8Vm9Qcsrjo4AAj4qi3qKAuhsNAgRuWRy091avBcnirC5uV5mtX08bpW-aWxbF3wpGryJcTX72fQmB3_T-6GtvBFnAG6e6A-vxLFCBhZYwAftq0N3gDUzsK_WBpB8kiaZDOKqWrdOIKh8EMsgZphpFjAFN6rLdU1EdimfzeHzDnlOSJw4n_x4cCzmu6kq3jjLcYIW7hdVFE50lc3I3BhzSsIY21sMyzbsH6K_x2oDZQ',
                   'csrftoken': 'oDXWcUGxiDdX6jQwpmA4UccG9tpXehoQ',
                   'sessionid': 'hqlh2nvwchsmr2ce3y2upd72hib8ip0t'},
    'headers': [   (b'host', b'localhost:8000'),
                   (   b'user-agent',
                       b'Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:146.0) Ge'
                       b'cko/20100101 Firefox/146.0'),
                   (b'accept', b'*/*'),
                   (b'accept-language', b'en-US,en;q=0.5'),
                   (b'accept-encoding', b'gzip, deflate, br, zstd'),
                   (b'sec-websocket-version', b'13'),
                   (b'origin', b'http://localhost:8000'),
                   (b'sec-websocket-extensions', b'permessage-deflate'),
                   (b'sec-websocket-key', b'C494zb+j0DxOUy2nYNz1wg=='),
                   (b'connection', b'Upgrade'),
                   (   b'cookie',
                       b'__clerk_db_jwt_6BrvHZzA=dvb_36zWdVtpRg44VAymSXpCoN2m'
                       b'tVt; __clerk_db_jwt=dvb_36zWdVtpRg44VAymSXpCoN2mtVt;'
                       b' __session=eyJhbGciOiJSUzI1NiIsImNhdCI6ImNsX0I3ZDRQR'
                       b'DExMUFBQSIsImtpZCI6Imluc18yd2l4VEVtb2Zob3ZrMUdGbkhBN'
                       b'Vp5bHhiQzAiLCJ0eXAiOiJKV1QifQ.eyJhenAiOiJodHRwOi8vbG'
                       b'9jYWxob3N0OjUxNzMiLCJleHAiOjE3NjYwMTYwOTUsImZ2YSI6Wz'
                       b'kzLC0xXSwiaWF0IjoxNzY2MDE2MDM1LCJpc3MiOiJodHRwczovL3'
                       b'N0aWxsLXRpY2stNjAuY2xlcmsuYWNjb3VudHMuZGV2IiwibmJmIj'
                       b'oxNzY2MDE2MDI1LCJzaWQiOiJzZXNzXzM2elhWSUJRbm9qRlYwYX'
                       b'UzN1V4U1RFY3VjdCIsInN0cyI6ImFjdGl2ZSIsInN1YiI6InVzZX'
                       b'JfMndreTZVQ1dTWUNMVEplY0NRWGlUQWZPbFRFIiwidiI6Mn0.Ko'
                       b'drj8gT9kuajp1Dr4pFH1m28k5logANOGWP3j-RWzQKN_buZnsQmV'
                       b'Wcc3dxWYHL42dtqBJxrLjTSPDdv5VTYe0EMipNl65bQl1QSr-puC'
                       b'ge8Vm9Qcsrjo4AAj4qi3qKAuhsNAgRuWRy091avBcnirC5uV5mtX'
                       b'08bpW-aWxbF3wpGryJcTX72fQmB3_T-6GtvBFnAG6e6A-vxLFCBh'
                       b'ZYwAftq0N3gDUzsK_WBpB8kiaZDOKqWrdOIKh8EMsgZphpFjAFN6'
                       b'rLdU1EdimfzeHzDnlOSJw4n_x4cCzmu6kq3jjLcYIW7hdVFE50lc'
                       b'3I3BhzSsIY21sMyzbsH6K_x2oDZQ; __session_6BrvHZzA=eyJ'
                       b'hbGciOiJSUzI1NiIsImNhdCI6ImNsX0I3ZDRQRDExMUFBQSIsImt'
                       b'pZCI6Imluc18yd2l4VEVtb2Zob3ZrMUdGbkhBNVp5bHhiQzAiLCJ'
                       b'0eXAiOiJKV1QifQ.eyJhenAiOiJodHRwOi8vbG9jYWxob3N0OjUx'
                       b'NzMiLCJleHAiOjE3NjYwMTYwOTUsImZ2YSI6WzkzLC0xXSwiaWF0'
                       b'IjoxNzY2MDE2MDM1LCJpc3MiOiJodHRwczovL3N0aWxsLXRpY2st'
                       b'NjAuY2xlcmsuYWNjb3VudHMuZGV2IiwibmJmIjoxNzY2MDE2MDI1'
                       b'LCJzaWQiOiJzZXNzXzM2elhWSUJRbm9qRlYwYXUzN1V4U1RFY3Vj'
                       b'dCIsInN0cyI6ImFjdGl2ZSIsInN1YiI6InVzZXJfMndreTZVQ1dT'
                       b'WUNMVEplY0NRWGlUQWZPbFRFIiwidiI6Mn0.Kodrj8gT9kuajp1D'
                       b'r4pFH1m28k5logANOGWP3j-RWzQKN_buZnsQmVWcc3dxWYHL42dt'
                       b'qBJxrLjTSPDdv5VTYe0EMipNl65bQl1QSr-puCge8Vm9Qcsrjo4A'
                       b'Aj4qi3qKAuhsNAgRuWRy091avBcnirC5uV5mtX08bpW-aWxbF3wp'
                       b'GryJcTX72fQmB3_T-6GtvBFnAG6e6A-vxLFCBhZYwAftq0N3gDUz'
                       b'sK_WBpB8kiaZDOKqWrdOIKh8EMsgZphpFjAFN6rLdU1EdimfzeHz'
                       b'DnlOSJw4n_x4cCzmu6kq3jjLcYIW7hdVFE50lc3I3BhzSsIY21sM'
                       b'yzbsH6K_x2oDZQ; __client_uat_6BrvHZzA=1766010396; __'
                       b'client_uat=1766010396; csrftoken=oDXWcUGxiDdX6jQwpmA'
                       b'4UccG9tpXehoQ; sessionid=hqlh2nvwchsmr2ce3y2upd72hib'
                       b'8ip0t'),
                   (b'sec-fetch-dest', b'empty'),
                   (b'sec-fetch-mode', b'websocket'),
                   (b'sec-fetch-site', b'same-origin'),
                   (b'pragma', b'no-cache'),
                   (b'cache-control', b'no-cache'),
                   (b'upgrade', b'websocket')],
    'path': '/ws/chat/lobby/',
    'path_remaining': '',
    'query_string': b'',
    'raw_path': b'/ws/chat/lobby/',
    'root_path': '',
    'server': ['127.0.0.1', 8000],
    'session': <django.utils.functional.LazyObject object at 0x7f5c52566b10>,
    'subprotocols': [],
    'type': 'websocket',
    'url_route': {'args': (), 'kwargs': {'room_name': 'lobby'}},
    'user': <channels.auth.UserLazyObject object at 0x7f5c52308650>
}
"""