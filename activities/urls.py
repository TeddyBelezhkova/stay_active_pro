from django.urls import path
from .views import (
    ActivityCreateView,
    ActivityDeleteView,
    ActivityDetailView,
    ActivityListView,
    ActivityUpdateView, FameBoardView, ActivityCategoryListView, ActivityCategoryCreateView, ActivityCategoryUpdateView,
)

app_name = 'activities'

urlpatterns = [
    path('', ActivityListView.as_view(), name='list'),
    path('log/', ActivityCreateView.as_view(), name='create'),
    path('<int:pk>/', ActivityDetailView.as_view(), name='detail'),
    path('<int:pk>/edit/', ActivityUpdateView.as_view(), name='edit'),
    path('<int:pk>/delete/', ActivityDeleteView.as_view(), name='delete'),
    path('fame-board/', FameBoardView.as_view(), name='fame-board'),
    path('categories/', ActivityCategoryListView.as_view(), name='category-list'),
    path('categories/create/', ActivityCategoryCreateView.as_view(), name='category-create'),
    path('categories/<slug:slug>/edit/', ActivityCategoryUpdateView.as_view(), name='category-edit'),
]