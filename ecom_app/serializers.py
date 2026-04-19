from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password
from .models import CustomUser, LoginActivity


# ── User Serializers ───────────────────────────────────────────────────────────

class UserListSerializer(serializers.ModelSerializer):
    """Compact serializer for listing users in a table."""
    status      = serializers.CharField(source='status_label', read_only=True)
    role        = serializers.CharField(source='role_label',   read_only=True)
    full_address= serializers.CharField(source='get_full_address', read_only=True)
    profile_photo_url = serializers.SerializerMethodField()

    class Meta:
        model  = CustomUser
        fields = [
            'id', 'username', 'full_name', 'email', 'phone_number',
            'date_of_birth', 'gender', 'profile_photo_url',
            'address_line1', 'address_line2', 'city', 'state',
            'pincode', 'country', 'full_address',
            'is_active', 'status', 'role',
            'created_at', 'updated_at', 'last_login',
        ]

    def get_profile_photo_url(self, obj):
        request = self.context.get('request')
        if obj.profile_photo and request:
            return request.build_absolute_uri(obj.profile_photo.url)
        return None


class UserDetailSerializer(serializers.ModelSerializer):
    """Full serializer for a single user's profile."""
    status        = serializers.CharField(source='status_label',    read_only=True)
    role          = serializers.CharField(source='role_label',      read_only=True)
    full_address  = serializers.CharField(source='get_full_address', read_only=True)
    gender_display= serializers.CharField(source='get_gender_display', read_only=True)
    profile_photo_url = serializers.SerializerMethodField()

    class Meta:
        model  = CustomUser
        fields = [
            'id', 'username', 'full_name', 'email', 'phone_number',
            'date_of_birth', 'gender', 'gender_display', 'profile_photo_url',
            'address_line1', 'address_line2', 'city', 'state',
            'pincode', 'country', 'full_address',
            'is_active', 'status', 'role',
            'created_at', 'updated_at', 'last_login', 'last_login_ip',
        ]

    def get_profile_photo_url(self, obj):
        request = self.context.get('request')
        if obj.profile_photo and request:
            return request.build_absolute_uri(obj.profile_photo.url)
        return None


class UserCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating a new user via API."""
    password  = serializers.CharField(write_only=True, validators=[validate_password])
    password2 = serializers.CharField(write_only=True, label='Confirm Password')

    class Meta:
        model  = CustomUser
        fields = [
            'username', 'email', 'password', 'password2',
            'full_name', 'phone_number', 'date_of_birth', 'gender',
            'address_line1', 'address_line2', 'city', 'state',
            'pincode', 'country',
        ]

    def validate(self, attrs):
        if attrs['password'] != attrs.pop('password2'):
            raise serializers.ValidationError({'password': 'Passwords do not match.'})
        return attrs

    def validate_email(self, value):
        if CustomUser.objects.filter(email=value).exists():
            raise serializers.ValidationError('This email is already registered.')
        return value

    def create(self, validated_data):
        password = validated_data.pop('password')
        user = CustomUser(**validated_data)
        user.set_password(password)
        user.is_active = True
        user.save()
        return user


class UserUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating user profile."""
    class Meta:
        model  = CustomUser
        fields = [
            'full_name', 'phone_number', 'date_of_birth', 'gender',
            'address_line1', 'address_line2', 'city', 'state',
            'pincode', 'country', 'profile_photo',
        ]


class UserStatusSerializer(serializers.ModelSerializer):
    """Serializer for toggling active status only."""
    class Meta:
        model  = CustomUser
        fields = ['is_active']


# ── Login Activity Serializer ──────────────────────────────────────────────────

class LoginActivitySerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)

    class Meta:
        model  = LoginActivity
        fields = ['id', 'username', 'login_time', 'ip_address', 'was_successful']


# ── Stats Serializer ───────────────────────────────────────────────────────────

class DashboardStatsSerializer(serializers.Serializer):
    total_users    = serializers.IntegerField()
    active_users   = serializers.IntegerField()
    inactive_users = serializers.IntegerField()
    new_today      = serializers.IntegerField()


# ── Auth Serializers ───────────────────────────────────────────────────────────

class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)


class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True, validators=[validate_password])
    new_password2= serializers.CharField(write_only=True, label='Confirm New Password')

    def validate(self, attrs):
        if attrs['new_password'] != attrs['new_password2']:
            raise serializers.ValidationError({'new_password': 'Passwords do not match.'})
        return attrs
