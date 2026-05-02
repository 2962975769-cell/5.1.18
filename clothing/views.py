from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Count, Avg, Sum
from django.utils import timezone
from datetime import timedelta
from .models import ClothingItem, EthnicGroup, ClothingCategory, Favorite, BrowsingHistory
from .forms import ClothingItemForm, ClothingFilterForm, EthnicGroupForm, ClothingCategoryForm
from crawler.spark_processor import SparkDataProcessor
from analytics.models import PriceDistribution, RegionSales, EthnicClassification

def home(request):
    featured_items = ClothingItem.objects.filter(is_featured=True, is_active=True)[:8]
    recent_items = ClothingItem.objects.filter(is_active=True).order_by('-created_at')[:12]
    ethnic_groups = EthnicGroup.objects.annotate(item_count=Count('clothing_items')).order_by('-item_count')[:10]
    
    context = {
        'featured_items': featured_items,
        'recent_items': recent_items,
        'ethnic_groups': ethnic_groups,
    }
    return render(request, 'clothing/home.html', context)

def clothing_list(request):
    items = ClothingItem.objects.filter(is_active=True)
    form = ClothingFilterForm(request.GET)
    
    if form.is_valid():
        ethnic_group = form.cleaned_data.get('ethnic_group')
        category = form.cleaned_data.get('category')
        min_price = form.cleaned_data.get('min_price')
        max_price = form.cleaned_data.get('max_price')
        region = form.cleaned_data.get('region')
        keyword = form.cleaned_data.get('keyword')
        sort_by = form.cleaned_data.get('sort_by')
        
        if ethnic_group:
            items = items.filter(ethnic_group=ethnic_group)
        if category:
            items = items.filter(category=category)
        if min_price:
            items = items.filter(price__gte=min_price)
        if max_price:
            items = items.filter(price__lte=max_price)
        if region:
            items = items.filter(region__icontains=region)
        if keyword:
            items = items.filter(
                Q(name__icontains=keyword) |
                Q(description__icontains=keyword) |
                Q(tags__name__icontains=keyword)
            ).distinct()
        if sort_by:
            items = items.order_by(sort_by)
    
    paginator = Paginator(items, 24)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    ethnic_groups = EthnicGroup.objects.all()
    categories = ClothingCategory.objects.filter(parent__isnull=True)
    
    context = {
        'items': page_obj,
        'form': form,
        'ethnic_groups': ethnic_groups,
        'categories': categories,
        'page_obj': page_obj,
    }
    return render(request, 'clothing/list.html', context)

def clothing_detail(request, item_id):
    item = get_object_or_404(ClothingItem, id=item_id)
    
    if request.user.is_authenticated:
        BrowsingHistory.objects.create(user=request.user, clothing=item)
    
    related_items = ClothingItem.objects.filter(
        ethnic_group=item.ethnic_group,
        is_active=True
    ).exclude(id=item.id)[:6]
    
    is_favorited = False
    if request.user.is_authenticated:
        is_favorited = Favorite.objects.filter(user=request.user, clothing=item).exists()
    
    price_history = item.price_history.all()[:30]
    
    context = {
        'item': item,
        'related_items': related_items,
        'is_favorited': is_favorited,
        'price_history': price_history,
    }
    return render(request, 'clothing/detail.html', context)

@login_required
def toggle_favorite(request, item_id):
    item = get_object_or_404(ClothingItem, id=item_id)
    favorite, created = Favorite.objects.get_or_create(user=request.user, clothing=item)
    
    if not created:
        favorite.delete()
        messages.success(request, '已取消收藏')
    else:
        messages.success(request, '已添加到收藏')
    
    return redirect('clothing:detail', item_id=item_id)

@login_required
def favorite_list(request):
    favorites = Favorite.objects.filter(user=request.user).select_related('clothing')
    
    paginator = Paginator(favorites, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'favorites': page_obj,
        'page_obj': page_obj,
    }
    return render(request, 'clothing/favorites.html', context)

def ethnic_group_list(request):
    ethnic_groups = EthnicGroup.objects.annotate(
        item_count=Count('clothing_items', filter=Q(clothing_items__is_active=True))
    ).order_by('-item_count')
    
    context = {
        'ethnic_groups': ethnic_groups,
    }
    return render(request, 'clothing/ethnic_groups.html', context)

def ethnic_group_detail(request, ethnic_id):
    ethnic_group = get_object_or_404(EthnicGroup, id=ethnic_id)
    items = ClothingItem.objects.filter(ethnic_group=ethnic_group, is_active=True)
    
    paginator = Paginator(items, 24)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'ethnic_group': ethnic_group,
        'items': page_obj,
        'page_obj': page_obj,
    }
    return render(request, 'clothing/ethnic_group_detail.html', context)

def category_list(request):
    categories = ClothingCategory.objects.filter(parent__isnull=True).prefetch_related('children')
    
    context = {
        'categories': categories,
    }
    return render(request, 'clothing/categories.html', context)

def category_detail(request, category_id):
    category = get_object_or_404(ClothingCategory, id=category_id)
    
    child_categories = category.children.all()
    category_ids = [category.id] + [child.id for child in child_categories]
    
    items = ClothingItem.objects.filter(category_id__in=category_ids, is_active=True)
    
    paginator = Paginator(items, 24)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'category': category,
        'items': page_obj,
        'page_obj': page_obj,
        'child_categories': child_categories,
    }
    return render(request, 'clothing/category_detail.html', context)

@login_required
def admin_clothing_list(request):
    if not request.user.is_admin():
        messages.error(request, '您没有权限访问此页面')
        return redirect('clothing:home')
    
    items = ClothingItem.objects.all().select_related('ethnic_group', 'category')
    
    paginator = Paginator(items, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'items': page_obj,
        'page_obj': page_obj,
    }
    return render(request, 'clothing/admin_list.html', context)

@login_required
def admin_clothing_create(request):
    if not request.user.is_admin():
        messages.error(request, '您没有权限访问此页面')
        return redirect('clothing:home')
    
    if request.method == 'POST':
        form = ClothingItemForm(request.POST, request.FILES)
        if form.is_valid():
            item = form.save()
            messages.success(request, '服饰创建成功')
            return redirect('clothing:admin_detail', item_id=item.id)
    else:
        form = ClothingItemForm()
    
    context = {
        'form': form,
        'is_edit': False,
    }
    return render(request, 'clothing/admin_form.html', context)

@login_required
def admin_clothing_edit(request, item_id):
    if not request.user.is_admin():
        messages.error(request, '您没有权限访问此页面')
        return redirect('clothing:home')
    
    item = get_object_or_404(ClothingItem, id=item_id)
    
    if request.method == 'POST':
        form = ClothingItemForm(request.POST, request.FILES, instance=item)
        if form.is_valid():
            form.save()
            messages.success(request, '服饰更新成功')
            return redirect('clothing:admin_detail', item_id=item.id)
    else:
        form = ClothingItemForm(instance=item)
    
    context = {
        'form': form,
        'item': item,
        'is_edit': True,
    }
    return render(request, 'clothing/admin_form.html', context)

@login_required
def admin_clothing_detail(request, item_id):
    if not request.user.is_admin():
        messages.error(request, '您没有权限访问此页面')
        return redirect('clothing:home')
    
    item = get_object_or_404(ClothingItem, id=item_id)
    
    context = {
        'item': item,
    }
    return render(request, 'clothing/admin_detail.html', context)
