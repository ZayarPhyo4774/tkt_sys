from django.contrib import admin

from accounts.models import Profile


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "role", "department", "email_notifications", "created_at")
    list_filter = ("role", "email_notifications", "department")
    search_fields = ("user__username", "user__email", "user__first_name", "user__last_name")
