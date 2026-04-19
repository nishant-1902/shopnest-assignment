from django.urls import path
from . import views

urlpatterns = [

    # ── AUTH ──────────────────────────────────────────────────────────────────
    path('', views.login_view, name='login'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('register/', views.register_view, name='register'),

    # ── DASHBOARD REDIRECT ────────────────────────────────────────────────────
    path('dashboard/', views.dashboard_view, name='dashboard'),

    # ── ADMIN PANEL ───────────────────────────────────────────────────────────
    path('panel/', views.admin_dashboard_view, name='admin_dashboard'),
    path('panel/add-user/', views.admin_add_user_view, name='admin_add_user'),
    path('panel/user/<int:user_id>/', views.admin_user_detail, name='admin_user_detail'),
    path('panel/user/<int:user_id>/toggle/', views.toggle_user_status, name='toggle_user_status'),
    path('panel/user/<int:user_id>/edit/', views.edit_user, name='edit_user'),
    path('panel/user/<int:user_id>/delete/', views.delete_user, name='delete_user'),

    # ── USER ──────────────────────────────────────────────────────────────────
    path('user-dashboard/', views.user_dashboard_view, name='user_dashboard'),
    path('profile/', views.user_profile_view, name='user_profile'),

    # ── SIMPLE JSON API (session-based) ───────────────────────────────────────
    path('api/users/', views.api_users, name='api_users'),
    path('api/stats/', views.api_stats, name='api_stats'),
]