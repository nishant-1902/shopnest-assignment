from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from . import api_views

urlpatterns = [

    # ── AUTH ──────────────────────────────────────────────────────────────────
    path('auth/login/',            api_views.APILoginView.as_view(),          name='api_login'),
    path('auth/logout/',           api_views.APILogoutView.as_view(),         name='api_logout'),
    path('auth/token/refresh/',    TokenRefreshView.as_view(),                name='api_token_refresh'),
    path('auth/change-password/',  api_views.APIChangePasswordView.as_view(), name='api_change_password'),

    # ── USERS (Admin only) ────────────────────────────────────────────────────
    path('users/',                        api_views.APIUserListView.as_view(),     name='api_user_list'),
    path('users/create/',                 api_views.APIUserCreateView.as_view(),   name='api_user_create'),
    path('users/<int:pk>/',               api_views.APIUserDetailView.as_view(),   name='api_user_detail'),
    path('users/<int:pk>/update/',        api_views.APIUserUpdateView.as_view(),   name='api_user_update'),
    path('users/<int:pk>/delete/',        api_views.APIUserDeleteView.as_view(),   name='api_user_delete'),
    path('users/<int:pk>/toggle-status/', api_views.APIToggleStatusView.as_view(), name='api_toggle_status'),

    # ── MY PROFILE (Any logged-in user) ──────────────────────────────────────
    path('me/',        api_views.APIMyProfileView.as_view(), name='api_me'),
    path('me/update/', api_views.APIMyProfileView.as_view(), name='api_me_update'),

    # ── DASHBOARD STATS & ACTIVITY ────────────────────────────────────────────
    path('stats/',          api_views.APIDashboardStatsView.as_view(), name='api_stats_v1'),
    path('login-activity/', api_views.APILoginActivityView.as_view(),  name='api_login_activity'),
]