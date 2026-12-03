from django.urls import path
from .views import AddCommentView, DeleteCommentView, ToggleKudosView

app_name = 'social'

urlpatterns = [
    path('activity/<int:pk>/kudos/', ToggleKudosView.as_view(), name='toggle-kudos'),
    path('activity/<int:pk>/comment/', AddCommentView.as_view(), name='add-comment'),
    path('comment/<int:pk>/delete/', DeleteCommentView.as_view(), name='delete-comment'),
]