from django.contrib import admin
from .models import UserProfile
@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "role", "institution_name", "is_approved", "created_at")
    list_filter = ("role", "is_approved")
    search_fields = ("user__username", "institution_name")
