import json
from channels.generic.websocket import AsyncWebsocketConsumer
from .services import AIService
from openai import AsyncOpenAI
from django.conf import settings
from channels.db import database_sync_to_async
from .models import ChatSession, ChatMessage

class AIChatConsumer(AsyncWebsocketConsumer):
    @database_sync_to_async
    def get_or_create_session(self, session_id=None):
        user = self.scope.get("user")
        if user and not user.is_authenticated:
            user = None
        if session_id:
            try:
                return ChatSession.objects.get(id=session_id)
            except ChatSession.DoesNotExist:
                pass
        return ChatSession.objects.create(user=user)

    @database_sync_to_async
    def save_message(self, session, role, content):
        return ChatMessage.objects.create(session=session, role=role, content=content)

    @database_sync_to_async
    def get_chat_history(self, session):
        messages = ChatMessage.objects.filter(session=session).order_by('created_at')[:20]
        history = ""
        for msg in messages:
            role = "Vendor" if msg.role == "user" else "Assistant"
            history += f"{role}: {msg.content}\n\n"
        return history

    async def connect(self):
        await self.accept()

    async def disconnect(self, close_code):
        pass

    async def receive(self, text_data):
        data = json.loads(text_data)
        message = data["message"]
        provider = data.get("provider", "gemini")
        session_id = data.get("session_id")
        
        session = await self.get_or_create_session(session_id)
        await self.save_message(session, "user", message)
        
        history_text = await self.get_chat_history(session)

        from .services import get_products_context
        from google import genai
        
        context = await get_products_context()
        client = genai.Client(api_key=settings.GEMINI_API_KEY)
        
        stream = await client.aio.models.generate_content_stream(
            model="gemini-2.5-flash",
            contents=f"System: You are an agriculture expert. Suggest products from this list if relevant: {context}\n\nConversation History:\n{history_text}\nAssistant:"
        )
        
        full_reply = ""
        async for chunk in stream:
            content = chunk.text
            if content:
                full_reply += content
                await self.send(text_data=json.dumps({
                    "type": "chunk",
                    "content": content
                }))
        
        await self.save_message(session, "assistant", full_reply)
