from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Q
from django.utils import timezone
from django.core.paginator import Paginator
from .models import CustomUser, LoginActivity
from .forms import LoginForm, UserRegistrationForm, UserEditForm


def is_admin(user):
    return user.is_staff or user.is_superuser


def get_client_ip(request):
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        return x_forwarded_for.split(',')[0]
    return request.META.get('REMOTE_ADDR')


# ─── AUTH ──────────────────────────────────────────────────────────────────────

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            if not user.is_active:
                messages.error(request, 'Your account is inactive. Contact the administrator.')
                LoginActivity.objects.create(user=user, ip_address=get_client_ip(request),
                    user_agent=request.META.get('HTTP_USER_AGENT', ''), was_successful=False)
                return render(request, 'ecom_app/login.html', {'form': form})
            login(request, user)
            user.last_login_ip = get_client_ip(request)
            user.save(update_fields=['last_login_ip'])
            LoginActivity.objects.create(user=user, ip_address=get_client_ip(request),
                user_agent=request.META.get('HTTP_USER_AGENT', ''), was_successful=True)
            messages.success(request, f'Welcome back, {user.get_display_name()}!')
            return redirect('admin_dashboard' if user.is_staff else 'user_dashboard')
        else:
            messages.error(request, 'Invalid username or password.')
    else:
        form = LoginForm()
    return render(request, 'ecom_app/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out successfully.')
    return redirect('login')


def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save(commit=False)
            user.full_name = form.cleaned_data['full_name']
            user.phone_number = form.cleaned_data['phone_number']
            user.date_of_birth = form.cleaned_data['date_of_birth']
            user.gender = form.cleaned_data['gender']
            user.address_line1 = form.cleaned_data['address_line1']
            user.address_line2 = form.cleaned_data.get('address_line2', '')
            user.city = form.cleaned_data['city']
            user.state = form.cleaned_data['state']
            user.pincode = form.cleaned_data['pincode']
            user.country = form.cleaned_data.get('country', 'India')
            user.is_active = True
            user.save()
            messages.success(request, 'Registration successful! You can now log in.')
            return redirect('login')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = UserRegistrationForm()
    return render(request, 'ecom_app/register.html', {'form': form})


# ─── DASHBOARD REDIRECT ────────────────────────────────────────────────────────

@login_required
def dashboard_view(request):
    if request.user.is_staff:
        return redirect('admin_dashboard')
    return redirect('user_dashboard')


# ─── ADMIN VIEWS ───────────────────────────────────────────────────────────────

@login_required
@user_passes_test(is_admin, login_url='login')
def admin_dashboard_view(request):
    search = request.GET.get('search', '').strip()
    status_filter = request.GET.get('status', '')
    users = CustomUser.objects.filter(is_staff=False)
    if search:
        users = users.filter(
            Q(username__icontains=search) | Q(full_name__icontains=search) |
            Q(email__icontains=search) | Q(phone_number__icontains=search) |
            Q(city__icontains=search)
        )
    if status_filter == 'active':
        users = users.filter(is_active=True)
    elif status_filter == 'inactive':
        users = users.filter(is_active=False)
    paginator = Paginator(users, 10)
    users_page = paginator.get_page(request.GET.get('page', 1))
    total_users   = CustomUser.objects.filter(is_staff=False).count()
    active_users  = CustomUser.objects.filter(is_staff=False, is_active=True).count()
    inactive_users= CustomUser.objects.filter(is_staff=False, is_active=False).count()
    new_today     = CustomUser.objects.filter(is_staff=False, created_at__date=timezone.now().date()).count()
    recent_logins = LoginActivity.objects.select_related('user').filter(was_successful=True)[:5]
    return render(request, 'ecom_app/admin_dashboard.html', {
        'users': users_page, 'total_users': total_users, 'active_users': active_users,
        'inactive_users': inactive_users, 'new_today': new_today,
        'search': search, 'status_filter': status_filter, 'recent_logins': recent_logins,
    })


@login_required
@user_passes_test(is_admin, login_url='login')
def admin_add_user_view(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save(commit=False)
            user.full_name = form.cleaned_data['full_name']
            user.phone_number = form.cleaned_data['phone_number']
            user.date_of_birth = form.cleaned_data['date_of_birth']
            user.gender = form.cleaned_data['gender']
            user.address_line1 = form.cleaned_data['address_line1']
            user.address_line2 = form.cleaned_data.get('address_line2', '')
            user.city = form.cleaned_data['city']
            user.state = form.cleaned_data['state']
            user.pincode = form.cleaned_data['pincode']
            user.country = form.cleaned_data.get('country', 'India')
            user.is_active = True
            user.save()
            messages.success(request, f'User "{user.username}" created successfully.')
            return redirect('admin_dashboard')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = UserRegistrationForm()
    return render(request, 'ecom_app/admin_add_user.html', {'form': form})


@login_required
@user_passes_test(is_admin, login_url='login')
def admin_user_detail(request, user_id):
    user = get_object_or_404(CustomUser, id=user_id, is_staff=False)
    login_history = LoginActivity.objects.filter(user=user)[:10]
    return render(request, 'ecom_app/user_detail.html', {
        'viewed_user': user, 'login_history': login_history,
    })


@login_required
@user_passes_test(is_admin, login_url='login')
def toggle_user_status(request, user_id):
    if request.method == 'POST':
        user = get_object_or_404(CustomUser, id=user_id, is_staff=False)
        user.is_active = not user.is_active
        user.save(update_fields=['is_active'])
        action = 'activated' if user.is_active else 'deactivated'
        return JsonResponse({
            'success': True, 'is_active': user.is_active,
            'status_label': user.status_label,
            'message': f'User {user.username} has been {action}.',
        })
    return JsonResponse({'success': False}, status=405)


@login_required
@user_passes_test(is_admin, login_url='login')
def edit_user(request, user_id):
    user = get_object_or_404(CustomUser, id=user_id, is_staff=False)
    if request.method == 'POST':
        form = UserEditForm(request.POST, request.FILES, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, f'User "{user.username}" updated successfully.')
            return redirect('admin_dashboard')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = UserEditForm(instance=user)
    return render(request, 'ecom_app/edit_user.html', {'form': form, 'edited_user': user})


@login_required
@user_passes_test(is_admin, login_url='login')
def delete_user(request, user_id):
    if request.method == 'POST':
        user = get_object_or_404(CustomUser, id=user_id, is_staff=False)
        username = user.username
        user.delete()
        messages.success(request, f'User "{username}" has been deleted.')
    return redirect('admin_dashboard')


# ─── USER VIEWS ────────────────────────────────────────────────────────────────

@login_required
def user_dashboard_view(request):
    if request.user.is_staff:
        return redirect('admin_dashboard')
    login_history = LoginActivity.objects.filter(user=request.user)[:5]
    return render(request, 'ecom_app/user_dashboard.html', {'login_history': login_history})


@login_required
def user_profile_view(request):
    if request.method == 'POST':
        form = UserEditForm(request.POST, request.FILES, instance=request.user)
        form.fields.pop('is_active', None)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('user_profile')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = UserEditForm(instance=request.user)
        form.fields.pop('is_active', None)
    return render(request, 'ecom_app/user_profile.html', {'form': form})


# ─── JSON API ──────────────────────────────────────────────────────────────────

@login_required
@user_passes_test(is_admin, login_url='login')
def api_users(request):
    users = list(CustomUser.objects.filter(is_staff=False).values(
        'id', 'username', 'full_name', 'email', 'phone_number', 'city', 'state', 'is_active', 'created_at'
    ))
    for u in users:
        u['created_at'] = u['created_at'].strftime('%Y-%m-%d %H:%M')
        u['status'] = 'Active' if u['is_active'] else 'Inactive'
    return JsonResponse({'users': users, 'total': len(users)})


@login_required
@user_passes_test(is_admin, login_url='login')
def api_stats(request):
    return JsonResponse({
        'total':     CustomUser.objects.filter(is_staff=False).count(),
        'active':    CustomUser.objects.filter(is_staff=False, is_active=True).count(),
        'inactive':  CustomUser.objects.filter(is_staff=False, is_active=False).count(),
        'new_today': CustomUser.objects.filter(is_staff=False, created_at__date=timezone.now().date()).count(),
    })
