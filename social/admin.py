from django.contrib import admin
from .models import ActivityComment, Kudos

@admin.register(ActivityComment)
class ActivityCommentAdmin(admin.ModelAdmin):
    list_display = ("author", "activity", "created_at")
    search_fields = ("author__email", "activity__title", "content")

@admin.register(Kudos)
class KudosAdmin(admin.ModelAdmin):
    list_display = ("user", "activity", "created_at")
    search_fields = ("user__email", "activity__title")
