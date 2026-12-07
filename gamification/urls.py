from django.urls import path
from .views import (
    BadgeListView,
    ChallengeCreateView,
    ChallengeDetailView,
    ChallengeListView,
    ChallengeToggleJoinView,
    ChallengeUpdateView, BadgeReviewListView, BadgeReviewActionView, BadgeCreateView, BadgeUpdateView, BadgeDeleteView,
    ChallengeDeleteView,
)

app_name = 'gamification'

urlpatterns = [
    path('challenges/', ChallengeListView.as_view(), name='challenge-list'),
    path('challenges/create/', ChallengeCreateView.as_view(), name='challenge-create'),
    path('challenges/<slug:slug>/', ChallengeDetailView.as_view(), name='challenge-detail'),
    path('challenges/<slug:slug>/edit/', ChallengeUpdateView.as_view(), name='challenge-edit'),
    path('challenges/<slug:slug>/delete/', ChallengeDeleteView.as_view(), name='challenge-delete'),
    path('challenges/<slug:slug>/toggle-join/', ChallengeToggleJoinView.as_view(), name='challenge-toggle-join'),
    path('badges/', BadgeListView.as_view(), name='badge-list'),
    path('badges/reviews/', BadgeReviewListView.as_view(), name='badge-review-list'),
    path('badges/reviews/<int:pk>/decide/', BadgeReviewActionView.as_view(), name='badge-review-decide'),
    path('badges/create/', BadgeCreateView.as_view(), name='badge-create'),
    path('badges/<int:pk>/edit/', BadgeUpdateView.as_view(), name='badge-edit'),
    path('badges/<int:pk>/delete/', BadgeDeleteView.as_view(), name='badge-delete'),

]