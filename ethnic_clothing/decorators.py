from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages
from django.urls import reverse
from django.http import HttpResponseForbidden

def admin_required(function=None, redirect_field_name=None, login_url=None):
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            if not request.user.is_authenticated:
                path = request.build_absolute_uri()
                from django.contrib.auth.views import redirect_to_login
                return redirect_to_login(path, login_url, redirect_field_name)
            
            if not has_admin_permission(request.user):
                messages.error(request, '您没有权限访问此页面')
                return redirect('clothing:home')
            
            return view_func(request, *args, **kwargs)
        return _wrapped_view
    
    if function:
        return decorator(function)
    return decorator

def has_admin_permission(user):
    if not user.is_authenticated:
        return False
    
    if hasattr(user, 'is_superuser') and user.is_superuser:
        return True
    
    if hasattr(user, 'is_staff') and user.is_staff:
        return True
    
    if hasattr(user, 'role'):
        if user.role == 'admin':
            return True
    
    if hasattr(user, 'is_admin'):
        if callable(user.is_admin):
            return user.is_admin()
        return user.is_admin
    
    return False

def staff_required(function=None, redirect_field_name=None, login_url=None):
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            if not request.user.is_authenticated:
                path = request.build_absolute_uri()
                from django.contrib.auth.views import redirect_to_login
                return redirect_to_login(path, login_url, redirect_field_name)
            
            if not request.user.is_staff and not request.user.is_superuser:
                messages.error(request, '您没有权限访问此页面')
                return redirect('clothing:home')
            
            return view_func(request, *args, **kwargs)
        return _wrapped_view
    
    if function:
        return decorator(function)
    return decorator

def superuser_required(function=None, redirect_field_name=None, login_url=None):
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            if not request.user.is_authenticated:
                path = request.build_absolute_uri()
                from django.contrib.auth.views import redirect_to_login
                return redirect_to_login(path, login_url, redirect_field_name)
            
            if not request.user.is_superuser:
                messages.error(request, '您没有权限访问此页面')
                return redirect('clothing:home')
            
            return view_func(request, *args, **kwargs)
        return _wrapped_view
    
    if function:
        return decorator(function)
    return decorator
