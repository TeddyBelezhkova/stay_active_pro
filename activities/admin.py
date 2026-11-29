from django.contrib import admin
from .models import ActivityLog, ActivityCategory

@admin.register(ActivityCategory)
class ActivityCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "points_per_minute", "icon_name")
    search_fields = ("name",)
    prepopulated_fields = {"slug": ("name",)}

@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):
    list_display = ("title", "user", "category", "duration_minutes", "points_earned", "activity_date", "is_public")
    list_filter = ("category", "intensity", "is_public", "activity_date")
    search_fields = ("title", "user__email")
    readonly_fields = ("points_earned", "created_at", "updated_at")

