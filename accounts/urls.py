from django.urls import path
from .views import (
    ProfileDetailView,
    ProfileUpdateView,
    RegisterView,
    UserLoginView,
    UserLogoutView, HRProfileListView, HRManageBadgeView,
)

app_name = 'accounts'

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', UserLoginView.as_view(), name='login'),
    path('logout/', UserLogoutView.as_view(), name='logout'),
    path('profile/', ProfileDetailView.as_view(), name='profile-detail'),
    path('profile/edit/', ProfileUpdateView.as_view(), name='profile-edit'),
    path('directory/', HRProfileListView.as_view(), name='hr-profile-list'),
    path('directory/<int:user_pk>/badges/',HRManageBadgeView.as_view(), name='hr-manage-badge'),
]