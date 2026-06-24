from django.urls import path
from .views import DashboardAPIView, DebtorListAPIView

urlpatterns = [
    path('dashboard/', DashboardAPIView.as_view(), name='dashboard'),
    path('debtors/', DebtorListAPIView.as_view(), name='debtors_list'),
]
