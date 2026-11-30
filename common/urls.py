from django.urls import path
from .views import DashboardView, HomeView

app_name = 'common'

urlpatterns = [
    path('', HomeView.as_view(), name='home'),
    path('dashboard/', DashboardView.as_view(), name='dashboard'),
]