from django.urls import path
from .views import AIChatView, CropAnalysisAPIView, ImageAnalysisAPIView

urlpatterns = [
    path('chat/', AIChatView.as_view(), name='ai_chat'),
    path('analyze/', CropAnalysisAPIView.as_view(), name='crop_analysis'),
    path('analyze-image/', ImageAnalysisAPIView.as_view(), name='analyze_image'),
]
