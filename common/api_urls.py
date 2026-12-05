from django.urls import path
from rest_framework.authtoken.views import obtain_auth_token
from .api_views import (
    ActivityCategoryListAPIView,
    ActivityLogDetailAPIView,
    ActivityLogListCreateAPIView,
    ChallengeListAPIView,
    DepartmentLeaderboardAPIView,
)

app_name = 'api'

urlpatterns = [
    path('token/', obtain_auth_token, name='token-auth'),
    path('categories/', ActivityCategoryListAPIView.as_view(), name='category-list'),
    path('activities/', ActivityLogListCreateAPIView.as_view(), name='activity-list-create'),
    path('activities/<int:pk>/', ActivityLogDetailAPIView.as_view(), name='activity-detail'),
    path('challenges/', ChallengeListAPIView.as_view(), name='challenge-list'),
    path('leaderboard/', DepartmentLeaderboardAPIView.as_view(), name='department-leaderboard'),
]