from django.urls import path
from .views import DealerRegistrationView, GoogleLoginView

urlpatterns = [
    path('register/dealer/', DealerRegistrationView.as_view(), name='dealer_register'),
    path('login/google/', GoogleLoginView.as_view(), name='google_login'),
]
