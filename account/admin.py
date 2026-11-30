from django.contrib import admin

from account.models import LoginActivity, UserActivityLog


@admin.register(LoginActivity)
class LoginActivityAdmin(admin.ModelAdmin):
    list_display = ("user", "action", "ip_address", "short_user_agent", "created_at")
    list_filter = ("action", "created_at")
    search_fields = ("user__username", "ip_address", "user_agent")
    list_select_related = ("user",)
    date_hierarchy = "created_at"
    ordering = ("-created_at",)
    readonly_fields = ("user", "action", "ip_address", "user_agent", "created_at")

    @admin.display(description="Device / Browser")
    def short_user_agent(self, obj):
        if not obj.user_agent:
            return "-"
        return obj.user_agent[:75] + ("..." if len(obj.user_agent) > 75 else "")

    def has_add_permission(self, request):
        return False


@admin.register(UserActivityLog)
class UserActivityLogAdmin(admin.ModelAdmin):
    list_display = ("created_at", "actor", "action", "target_username", "short_details")
    list_filter = ("action", "created_at")
    search_fields = ("actor__username", "target_username", "action", "details")
    list_select_related = ("actor",)
    date_hierarchy = "created_at"
    ordering = ("-created_at",)
    readonly_fields = ("actor", "target_username", "action", "details", "created_at")

    @admin.display(description="Detallu")
    def short_details(self, obj):
        if not obj.details:
            return "-"
        return obj.details[:80] + ("..." if len(obj.details) > 80 else "")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False