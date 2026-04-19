from rest_framework import generics, status, permissions
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from django.db.models import Q
from django.utils import timezone

from .models import CustomUser, LoginActivity
from .serializers import (
    UserListSerializer, UserDetailSerializer,
    UserCreateSerializer, UserUpdateSerializer, UserStatusSerializer,
    LoginActivitySerializer, DashboardStatsSerializer,
    LoginSerializer, ChangePasswordSerializer,
)


# ── Permissions ────────────────────────────────────────────────────────────────

class IsAdminUser(permissions.BasePermission):
    """Only staff / superusers can access."""
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.is_staff)


# ── AUTH ENDPOINTS ─────────────────────────────────────────────────────────────

class APILoginView(APIView):
    """
    POST /api/v1/auth/login/
    Body: { "username": "...", "password": "..." }
    Returns JWT access + refresh tokens.
    """
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        username = serializer.validated_data['username']
        password = serializer.validated_data['password']
        user = authenticate(request, username=username, password=password)

        if user is None:
            return Response(
                {'error': 'Invalid username or password.'},
                status=status.HTTP_401_UNAUTHORIZED
            )

        if not user.is_active:
            return Response(
                {'error': 'Your account is inactive. Contact the administrator.'},
                status=status.HTTP_403_FORBIDDEN
            )

        # Generate JWT tokens
        refresh = RefreshToken.for_user(user)

        # Log the login activity
        ip = request.META.get('HTTP_X_FORWARDED_FOR', request.META.get('REMOTE_ADDR'))
        LoginActivity.objects.create(
            user=user, ip_address=ip,
            user_agent=request.META.get('HTTP_USER_AGENT', ''),
            was_successful=True,
        )

        return Response({
            'message':       f'Welcome, {user.get_display_name()}!',
            'access_token':  str(refresh.access_token),
            'refresh_token': str(refresh),
            'token_type':    'Bearer',
            'user': {
                'id':       user.id,
                'username': user.username,
                'email':    user.email,
                'full_name':user.get_display_name(),
                'is_staff': user.is_staff,
                'is_active':user.is_active,
            }
        }, status=status.HTTP_200_OK)


class APILogoutView(APIView):
    """
    POST /api/v1/auth/logout/
    Body: { "refresh_token": "..." }
    Blacklists the refresh token.
    """
    def post(self, request):
        try:
            refresh_token = request.data.get('refresh_token')
            token = RefreshToken(refresh_token)
            token.blacklist()
            return Response({'message': 'Logged out successfully.'}, status=status.HTTP_200_OK)
        except Exception:
            return Response({'error': 'Invalid token.'}, status=status.HTTP_400_BAD_REQUEST)


class APIChangePasswordView(APIView):
    """
    POST /api/v1/auth/change-password/
    Headers: Authorization: Bearer <access_token>
    Body: { "old_password": "...", "new_password": "...", "new_password2": "..." }
    """
    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        user = request.user
        if not user.check_password(serializer.validated_data['old_password']):
            return Response(
                {'error': 'Old password is incorrect.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        user.set_password(serializer.validated_data['new_password'])
        user.save()
        return Response({'message': 'Password changed successfully.'})


# ── USER ENDPOINTS ─────────────────────────────────────────────────────────────

class APIUserListView(generics.ListAPIView):
    """
    GET /api/v1/users/
    Admin only. Returns paginated list of all non-staff users.
    Query params: ?search=name&status=active|inactive
    """
    serializer_class   = UserListSerializer
    permission_classes = [IsAdminUser]

    def get_queryset(self):
        qs = CustomUser.objects.filter(is_staff=False)
        search = self.request.query_params.get('search', '').strip()
        status_filter = self.request.query_params.get('status', '')

        if search:
            qs = qs.filter(
                Q(username__icontains=search) | Q(full_name__icontains=search) |
                Q(email__icontains=search)    | Q(phone_number__icontains=search) |
                Q(city__icontains=search)
            )
        if status_filter == 'active':
            qs = qs.filter(is_active=True)
        elif status_filter == 'inactive':
            qs = qs.filter(is_active=False)

        return qs


class APIUserCreateView(generics.CreateAPIView):
    """
    POST /api/v1/users/create/
    Admin only. Create a new user.
    """
    serializer_class   = UserCreateSerializer
    permission_classes = [IsAdminUser]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(
            {'message': f'User "{user.username}" created successfully.',
             'user': UserDetailSerializer(user, context={'request': request}).data},
            status=status.HTTP_201_CREATED
        )


class APIUserDetailView(generics.RetrieveAPIView):
    """
    GET /api/v1/users/<id>/
    Admin: any user. Regular user: own profile only.
    """
    serializer_class = UserDetailSerializer

    def get_queryset(self):
        if self.request.user.is_staff:
            return CustomUser.objects.filter(is_staff=False)
        return CustomUser.objects.filter(id=self.request.user.id)

    def get_object(self):
        # Regular users can only view their own profile
        if not self.request.user.is_staff:
            return self.request.user
        return super().get_object()


class APIUserUpdateView(generics.UpdateAPIView):
    """
    PUT/PATCH /api/v1/users/<id>/update/
    Admin: any user. Regular user: own profile only.
    """
    serializer_class = UserUpdateSerializer
    parser_classes   = [MultiPartParser, FormParser, JSONParser]

    def get_queryset(self):
        if self.request.user.is_staff:
            return CustomUser.objects.filter(is_staff=False)
        return CustomUser.objects.filter(id=self.request.user.id)

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({
            'message': 'Profile updated successfully.',
            'user': UserDetailSerializer(instance, context={'request': request}).data
        })


class APIUserDeleteView(generics.DestroyAPIView):
    """
    DELETE /api/v1/users/<id>/delete/
    Admin only.
    """
    queryset           = CustomUser.objects.filter(is_staff=False)
    permission_classes = [IsAdminUser]

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        username = instance.username
        instance.delete()
        return Response({'message': f'User "{username}" deleted successfully.'})


class APIToggleStatusView(APIView):
    """
    PATCH /api/v1/users/<id>/toggle-status/
    Admin only. Toggle user active/inactive.
    """
    permission_classes = [IsAdminUser]

    def patch(self, request, pk):
        try:
            user = CustomUser.objects.get(pk=pk, is_staff=False)
        except CustomUser.DoesNotExist:
            return Response({'error': 'User not found.'}, status=status.HTTP_404_NOT_FOUND)

        user.is_active = not user.is_active
        user.save(update_fields=['is_active'])
        action = 'activated' if user.is_active else 'deactivated'

        return Response({
            'message':      f'User "{user.username}" has been {action}.',
            'id':           user.id,
            'username':     user.username,
            'is_active':    user.is_active,
            'status_label': user.status_label,
        })


# ── MY PROFILE ENDPOINT ────────────────────────────────────────────────────────

class APIMyProfileView(APIView):
    """
    GET  /api/v1/me/         → Get own profile
    PATCH /api/v1/me/update/ → Update own profile
    """
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get(self, request):
        serializer = UserDetailSerializer(request.user, context={'request': request})
        return Response(serializer.data)

    def patch(self, request):
        serializer = UserUpdateSerializer(
            request.user, data=request.data, partial=True,
            context={'request': request}
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({
            'message': 'Profile updated.',
            'user': UserDetailSerializer(request.user, context={'request': request}).data
        })


# ── DASHBOARD STATS ENDPOINT ───────────────────────────────────────────────────

class APIDashboardStatsView(APIView):
    """
    GET /api/v1/stats/
    Admin only. Returns summary counts.
    """
    permission_classes = [IsAdminUser]

    def get(self, request):
        data = {
            'total_users':    CustomUser.objects.filter(is_staff=False).count(),
            'active_users':   CustomUser.objects.filter(is_staff=False, is_active=True).count(),
            'inactive_users': CustomUser.objects.filter(is_staff=False, is_active=False).count(),
            'new_today':      CustomUser.objects.filter(
                                is_staff=False,
                                created_at__date=timezone.now().date()
                              ).count(),
        }
        serializer = DashboardStatsSerializer(data)
        return Response(serializer.data)


# ── LOGIN ACTIVITY ENDPOINT ────────────────────────────────────────────────────

class APILoginActivityView(generics.ListAPIView):
    """
    GET /api/v1/login-activity/
    Admin: all activity. User: own activity only.
    """
    serializer_class = LoginActivitySerializer

    def get_queryset(self):
        if self.request.user.is_staff:
            return LoginActivity.objects.select_related('user').all()[:50]
        return LoginActivity.objects.filter(user=self.request.user)[:10]
