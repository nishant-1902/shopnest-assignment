from django.contrib import admin
from .models import CustomUser, LoginActivity


@admin.register(CustomUser)
class CustomUserAdmin(admin.ModelAdmin):
    list_display = ['username', 'full_name', 'email', 'phone_number', 'city', 'is_active', 'is_staff', 'created_at']
    list_filter = ['is_active', 'is_staff', 'gender', 'created_at']
    search_fields = ['username', 'full_name', 'email', 'phone_number']
    readonly_fields = ['created_at', 'updated_at', 'last_login_ip']


@admin.register(LoginActivity)
class LoginActivityAdmin(admin.ModelAdmin):
    list_display = ['user', 'login_time', 'ip_address', 'was_successful']
    list_filter = ['was_successful', 'login_time']
    readonly_fields = ['login_time']
