from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.urls import reverse
from .forms import UserLoginForm, UserRegistrationForm, UserProfileForm, CustomUserChangeForm
from .models import CustomUser, UserProfile

def user_login(request):
    if request.user.is_authenticated:
        return redirect('users:profile')
    
    if request.method == 'POST':
        form = UserLoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            
            if user is not None:
                login(request, user)
                next_url = request.GET.get('next', reverse('users:profile'))
                messages.success(request, f'欢迎回来，{user.username}！')
                return redirect(next_url)
            else:
                messages.error(request, '用户名或密码错误')
    else:
        form = UserLoginForm()
    
    return render(request, 'users/login.html', {'form': form})

def user_logout(request):
    logout(request)
    messages.success(request, '您已成功退出登录')
    return redirect('users:login')

def user_register(request):
    if request.user.is_authenticated:
        return redirect('users:profile')
    
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            UserProfile.objects.create(user=user)
            login(request, user)
            messages.success(request, '注册成功！欢迎加入我们。')
            return redirect('users:profile')
    else:
        form = UserRegistrationForm()
    
    return render(request, 'users/register.html', {'form': form})

@login_required
def user_profile(request):
    user = request.user
    try:
        profile = user.profile
    except UserProfile.DoesNotExist:
        profile = UserProfile.objects.create(user=user)
    
    if request.method == 'POST':
        user_form = CustomUserChangeForm(request.POST, request.FILES, instance=user)
        profile_form = UserProfileForm(request.POST, instance=profile)
        
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, '个人资料更新成功！')
            return redirect('users:profile')
    else:
        user_form = CustomUserChangeForm(instance=user)
        profile_form = UserProfileForm(instance=profile)
    
    context = {
        'user': user,
        'profile': profile,
        'user_form': user_form,
        'profile_form': profile_form,
    }
    return render(request, 'users/profile.html', context)

@login_required
def user_favorites(request):
    user = request.user
    favorites = user.favorites.all()
    
    context = {
        'favorites': favorites,
    }
    return render(request, 'users/favorites.html', context)

@login_required
def admin_user_management(request):
    if not request.user.is_admin():
        messages.error(request, '您没有权限访问此页面')
        return redirect('home:home')
    
    users = CustomUser.objects.all()
    
    context = {
        'users': users,
    }
    return render(request, 'users/admin_user_management.html', context)

@login_required
def admin_user_detail(request, user_id):
    if not request.user.is_admin():
        messages.error(request, '您没有权限访问此页面')
        return redirect('home:home')
    
    user = get_object_or_404(CustomUser, id=user_id)
    
    context = {
        'target_user': user,
    }
    return render(request, 'users/admin_user_detail.html', context)
