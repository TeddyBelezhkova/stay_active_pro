from django.contrib import admin
from .models import Department

@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ("name", "lead", "member_count", "created_at")
    search_fields = ("name", "lead__email")
    prepopulated_fields = {"slug": ("name",)}
