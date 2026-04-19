from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone


class CustomUser(AbstractUser):
    """Extended user model with additional fields for e-commerce."""

    GENDER_CHOICES = [
        ('M', 'Male'),
        ('F', 'Female'),
        ('O', 'Other'),
        ('P', 'Prefer not to say'),
    ]

    # Personal Info
    full_name = models.CharField(max_length=150, blank=True)
    phone_number = models.CharField(max_length=15, blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES, blank=True)
    profile_photo = models.ImageField(
        upload_to='profile_photos/', null=True, blank=True
    )

    # Address
    address_line1 = models.CharField(max_length=255, blank=True)
    address_line2 = models.CharField(max_length=255, blank=True)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    pincode = models.CharField(max_length=10, blank=True)
    country = models.CharField(max_length=100, default='India', blank=True)

    # Status
    is_active = models.BooleanField(default=True)
    is_email_verified = models.BooleanField(default=False)

    # Timestamps
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    last_login_ip = models.GenericIPAddressField(null=True, blank=True)

    def __str__(self):
        return f"{self.username} ({self.email})"

    def get_full_address(self):
        parts = [
            self.address_line1,
            self.address_line2,
            self.city,
            self.state,
            self.pincode,
            self.country,
        ]
        return ', '.join(p for p in parts if p)

    def get_display_name(self):
        return self.full_name or self.username

    @property
    def status_label(self):
        return 'Active' if self.is_active else 'Inactive'

    @property
    def role_label(self):
        return 'Admin' if self.is_staff else 'User'

    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'
        ordering = ['-created_at']


class LoginActivity(models.Model):
    """Track user login activities."""
    user = models.ForeignKey(
        CustomUser, on_delete=models.CASCADE, related_name='login_activities'
    )
    login_time = models.DateTimeField(default=timezone.now)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    was_successful = models.BooleanField(default=True)

    class Meta:
        ordering = ['-login_time']
        verbose_name_plural = 'Login Activities'

    def __str__(self):
        return f"{self.user.username} - {self.login_time}"
