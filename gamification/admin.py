from django.contrib import admin
from .models import Badge, Challenge

@admin.register(Challenge)
class ChallengeAdmin(admin.ModelAdmin):
    list_display = ("title", "target_points", "start_date", "end_date", "participant_count", "is_active")
    list_filter = ("start_date", "is_active")
    search_fields = ("title",)
    prepopulated_fields = {"slug": ("title",)}
    filter_horizontal = ("participants",)

@admin.register(Badge)
class BadgeAdmin(admin.ModelAdmin):
    list_display = ("name", "badge_type", "points_threshold", "icon_name")
    search_fields = ("name",)
    list_filter = ('badge_type',)
    filter_horizontal = ("awarded_to",)
