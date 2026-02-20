from django.contrib import admin
from .models import UserProfile

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'governance_level', 'anganwadi_centre', 'sector_name', 'mandal_name')
    list_filter = ('governance_level', 'date_joined_system')
    search_fields = ('user__username', 'user__email', 'anganwadi_centre', 'sector_name')
    fieldsets = (
        ('User Information', {
            'fields': ('user',)
        }),
        ('Governance Level', {
            'fields': ('governance_level',)
        }),
        ('Location Details', {
            'fields': ('anganwadi_centre', 'sector_name', 'mandal_name', 'district_name', 'state_name'),
            'classes': ('collapse',)
        }),
    )
