from google import genai
from django.conf import settings
from asgiref.sync import sync_to_async
from products.models import Product

@sync_to_async
def get_products_context():
    products = Product.objects.all()[:50]
    if not products:
        return "No specific products available."
    return ", ".join([f"{p.name} ({p.category})" for p in products])

class GeminiService:
    @staticmethod
    async def chat(message):
        context = await get_products_context()
        client = genai.Client(api_key=settings.GEMINI_API_KEY)
        response = await client.aio.models.generate_content(
            model="gemini-2.5-flash",
            contents=f"System: You are an agriculture expert. Suggest products from this list if relevant: {context}\n\nUser: {message}"
        )
        return response.text

class AIService:
    @staticmethod
    async def generate(provider, message):
        return await GeminiService.chat(message)
