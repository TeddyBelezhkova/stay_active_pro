from django.urls import path
from .views import (
    DepartmentCreateView,
    DepartmentDeleteView,
    DepartmentDetailView,
    DepartmentListView,
    DepartmentUpdateView,
)

app_name = 'departments'
urlpatterns = [
    path('', DepartmentListView.as_view(), name='list'),
    path('create/', DepartmentCreateView.as_view(), name='create'),
    path('<slug:slug>/', DepartmentDetailView.as_view(), name='detail'),
    path('<slug:slug>/edit/', DepartmentUpdateView.as_view(), name='edit'),
    path('<slug:slug>/delete/', DepartmentDeleteView.as_view(), name='delete'),
]