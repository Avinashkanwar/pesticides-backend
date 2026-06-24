from rest_framework.views import APIView
from rest_framework.response import Response
from .services import AIService
from asgiref.sync import async_to_sync
from .models import ChatSession, ChatMessage

class AIChatView(APIView):
    def post(self, request):
        message = request.data.get("message")
        provider = request.data.get("provider", "gemini")
        session_id = request.data.get("session_id")
        
        user = request.user if request.user.is_authenticated else None
        if session_id:
            try:
                session = ChatSession.objects.get(id=session_id)
            except ChatSession.DoesNotExist:
                session = ChatSession.objects.create(user=user)
        else:
            session = ChatSession.objects.create(user=user)
            
        ChatMessage.objects.create(session=session, role="user", content=message)
        
        messages = ChatMessage.objects.filter(session=session).order_by('created_at')[:20]
        history_text = ""
        for msg in messages:
            role = "Vendor" if msg.role == "user" else "Assistant"
            history_text += f"{role}: {msg.content}\n\n"
        
        full_message = f"Conversation History:\n{history_text}\nAssistant:"
        
        answer = async_to_sync(AIService.generate)(provider, full_message)
        
        ChatMessage.objects.create(session=session, role="assistant", content=answer)
        
        return Response({
            "reply": answer, 
            "provider": provider,
            "session_id": session.id
        })

class CropAnalysisAPIView(APIView):
    def post(self, request):
        crop = request.data.get("crop")
        stage = request.data.get("stage")
        issue = request.data.get("issue")
        provider = request.data.get("provider", "gemini")
        session_id = request.data.get("session_id")
        
        user = request.user if request.user.is_authenticated else None
        if session_id:
            try:
                session = ChatSession.objects.get(id=session_id)
            except ChatSession.DoesNotExist:
                session = ChatSession.objects.create(user=user)
        else:
            session = ChatSession.objects.create(user=user)

        prompt = f"Crop: {crop}\nGrowth Stage: {stage}\nIssue: {issue}"
        ChatMessage.objects.create(session=session, role="user", content=prompt)

        full_message = f"""
        You are an expert Indian agriculture advisor.
        Crop: {crop}
        Growth Stage: {stage}
        Issue: {issue}

        Give:
        1. Problem Diagnosis
        2. Cause
        3. Recommended Pesticides
        4. Dosage
        5. Precautions
        """
        
        answer = async_to_sync(AIService.generate)(provider, full_message)

        ChatMessage.objects.create(session=session, role="assistant", content=answer)

        return Response({
            "crop": crop,
            "stage": stage,
            "issue": issue,
            "provider": provider,
            "session_id": session.id,
            "analysis": answer
        })

from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework import status
from google import genai
from google.genai import types
from django.conf import settings
import mimetypes
from .serializers import AttachmentSerializer

class ImageAnalysisAPIView(APIView):
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request):
        session_id = request.data.get("session_id")
        user = request.user if request.user.is_authenticated else None
        
        if session_id:
            try:
                session = ChatSession.objects.get(id=session_id)
            except ChatSession.DoesNotExist:
                session = ChatSession.objects.create(user=user)
        else:
            session = ChatSession.objects.create(user=user)

        data = request.data.copy()
        data['session'] = session.id
        
        serializer = AttachmentSerializer(data=data)
        if serializer.is_valid():
            attachment = serializer.save()
            
            ChatMessage.objects.create(session=session, role="user", content=f"[Image Uploaded] {attachment.file.name}")

            from .services import get_products_context
            context = async_to_sync(get_products_context)()

            client = genai.Client(api_key=settings.GEMINI_API_KEY)
            
            mime_type, _ = mimetypes.guess_type(attachment.file.path)
            if not mime_type:
                mime_type = "image/jpeg"

            with open(attachment.file.path, "rb") as f:
                image_bytes = f.read()

            try:
                response = client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=[
                        types.Part.from_bytes(
                            data=image_bytes,
                            mime_type=mime_type,
                        ),
                        f"System: You are an agriculture expert. Suggest products from this list if relevant: {context}\n\nAnalyze this crop image. Tell me the disease, cause, and recommend pesticides."
                    ]
                )
                answer = response.text
            except Exception as e:
                answer = f"Error analyzing image: {str(e)}"

            ChatMessage.objects.create(session=session, role="assistant", content=answer)

            return Response({
                "analysis": answer,
                "session_id": session.id,
                "attachment_url": attachment.file.url
            }, status=status.HTTP_201_CREATED)
            
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
