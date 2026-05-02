from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count, Sum, Avg, Min, Max, Q
from django.utils import timezone
from datetime import datetime, timedelta
import json
from clothing.models import ClothingItem, EthnicGroup, ClothingCategory, Favorite
from news.models import NewsArticle
from users.models import CustomUser
from analytics.models import PriceDistribution, RegionSales, EthnicClassification, DailyStatistics
from crawler.spark_processor import SparkDataProcessor
from crawler.models import CrawlTask, CrawlSource

@login_required
def dashboard_index(request):
    if not request.user.is_admin():
        messages.error(request, '您没有权限访问此页面')
        return redirect('clothing:home')
    
    today = timezone.now().date()
    yesterday = today - timedelta(days=1)
    last_30_days = today - timedelta(days=30)
    
    total_users = CustomUser.objects.count()
    new_users_today = CustomUser.objects.filter(date_joined__date=today).count()
    active_users = CustomUser.objects.filter(last_login__date__gte=yesterday).count()
    
    total_clothing = ClothingItem.objects.count()
    active_clothing = ClothingItem.objects.filter(is_active=True).count()
    new_clothing_today = ClothingItem.objects.filter(created_at__date=today).count()
    total_sales = ClothingItem.objects.aggregate(total=Sum('sales_count'))['total'] or 0
    
    total_news = NewsArticle.objects.filter(status='published').count()
    total_views = NewsArticle.objects.aggregate(total=Sum('view_count'))['total'] or 0
    
    total_favorites = Favorite.objects.count()
    
    ethnic_stats = EthnicGroup.objects.annotate(
        item_count=Count('clothing_items', filter=Q(clothing_items__is_active=True))
    ).order_by('-item_count')[:10]
    
    category_stats = ClothingCategory.objects.filter(parent__isnull=True).annotate(
        item_count=Count('clothing_items', filter=Q(clothing_items__is_active=True))
    ).order_by('-item_count')[:10]
    
    daily_stats = DailyStatistics.objects.filter(date__gte=last_30_days).order_by('date')
    
    price_stats = ClothingItem.objects.filter(is_active=True).aggregate(
        avg_price=Avg('price'),
        min_price=Min('price'),
        max_price=Max('price'),
    )
    
    processor = SparkDataProcessor()
    all_clothing = ClothingItem.objects.filter(is_active=True)
    
    price_analysis = processor.analyze_price_distribution(all_clothing)
    region_sales = processor.analyze_region_sales(all_clothing)
    ethnic_analysis = processor.analyze_ethnic_classification(all_clothing)
    
    price_distribution_labels = list(price_analysis.get('price_distribution', {}).keys())
    price_distribution_values = list(price_analysis.get('price_distribution', {}).values())
    
    region_labels = [r['region'] for r in region_sales[:10]]
    region_sales_values = [r['total_sales'] for r in region_sales[:10]]
    region_revenue_values = [r['total_revenue'] for r in region_sales[:10]]
    
    ethnic_labels = [e['ethnic_group'].name for e in ethnic_analysis[:10]]
    ethnic_item_counts = [e['total_items'] for e in ethnic_analysis[:10]]
    ethnic_sales_counts = [e['total_sales'] for e in ethnic_analysis[:10]]
    
    daily_labels = [s.date.strftime('%m-%d') for s in daily_stats]
    daily_views = [s.total_views for s in daily_stats]
    daily_favorites = [s.total_favorites for s in daily_stats]
    daily_new_items = [s.new_clothing_items for s in daily_stats]
    daily_new_users = [s.new_users for s in daily_stats]
    
    recent_tasks = CrawlTask.objects.all().order_by('-created_at')[:10]
    crawl_sources = CrawlSource.objects.all()
    
    context = {
        'total_users': total_users,
        'new_users_today': new_users_today,
        'active_users': active_users,
        'total_clothing': total_clothing,
        'active_clothing': active_clothing,
        'new_clothing_today': new_clothing_today,
        'total_sales': total_sales,
        'total_news': total_news,
        'total_views': total_views,
        'total_favorites': total_favorites,
        'ethnic_stats': ethnic_stats,
        'category_stats': category_stats,
        'price_stats': price_stats,
        'price_distribution_labels': json.dumps(price_distribution_labels),
        'price_distribution_values': json.dumps(price_distribution_values),
        'region_labels': json.dumps(region_labels),
        'region_sales_values': json.dumps(region_sales_values),
        'region_revenue_values': json.dumps(region_revenue_values),
        'ethnic_labels': json.dumps(ethnic_labels),
        'ethnic_item_counts': json.dumps(ethnic_item_counts),
        'ethnic_sales_counts': json.dumps(ethnic_sales_counts),
        'daily_labels': json.dumps(daily_labels),
        'daily_views': json.dumps(daily_views),
        'daily_favorites': json.dumps(daily_favorites),
        'daily_new_items': json.dumps(daily_new_items),
        'daily_new_users': json.dumps(daily_new_users),
        'recent_tasks': recent_tasks,
        'crawl_sources': crawl_sources,
        'today': today,
    }
    return render(request, 'dashboard/index.html', context)

@login_required
def data_analysis(request):
    if not request.user.is_admin():
        messages.error(request, '您没有权限访问此页面')
        return redirect('clothing:home')
    
    processor = SparkDataProcessor()
    all_clothing = ClothingItem.objects.filter(is_active=True)
    
    price_analysis = processor.analyze_price_distribution(all_clothing)
    region_sales = processor.analyze_region_sales(all_clothing)
    ethnic_analysis = processor.analyze_ethnic_classification(all_clothing)
    
    ethnic_groups = EthnicGroup.objects.all()
    
    context = {
        'price_analysis': price_analysis,
        'region_sales': region_sales[:15],
        'ethnic_analysis': ethnic_analysis,
        'ethnic_groups': ethnic_groups,
        'price_distribution': price_analysis.get('price_distribution', {}),
        'price_statistics': price_analysis.get('statistics', {}),
    }
    return render(request, 'dashboard/data_analysis.html', context)

@login_required
def price_distribution(request):
    if not request.user.is_admin():
        messages.error(request, '您没有权限访问此页面')
        return redirect('clothing:home')
    
    ethnic_group_id = request.GET.get('ethnic_group')
    processor = SparkDataProcessor()
    
    all_clothing = ClothingItem.objects.filter(is_active=True)
    ethnic_groups = EthnicGroup.objects.all()
    
    if ethnic_group_id:
        try:
            ethnic_group = EthnicGroup.objects.get(id=ethnic_group_id)
            all_clothing = all_clothing.filter(ethnic_group=ethnic_group)
        except EthnicGroup.DoesNotExist:
            ethnic_group = None
    else:
        ethnic_group = None
    
    price_analysis = processor.analyze_price_distribution(all_clothing)
    
    context = {
        'price_analysis': price_analysis,
        'price_distribution': price_analysis.get('price_distribution', {}),
        'price_statistics': price_analysis.get('statistics', {}),
        'ethnic_groups': ethnic_groups,
        'selected_ethnic': ethnic_group,
    }
    return render(request, 'dashboard/price_distribution.html', context)

@login_required
def region_analysis(request):
    if not request.user.is_admin():
        messages.error(request, '您没有权限访问此页面')
        return redirect('clothing:home')
    
    processor = SparkDataProcessor()
    all_clothing = ClothingItem.objects.filter(is_active=True)
    
    region_sales = processor.analyze_region_sales(all_clothing)
    
    context = {
        'region_sales': region_sales,
    }
    return render(request, 'dashboard/region_analysis.html', context)

@login_required
def ethnic_classification(request):
    if not request.user.is_admin():
        messages.error(request, '您没有权限访问此页面')
        return redirect('clothing:home')
    
    processor = SparkDataProcessor()
    all_clothing = ClothingItem.objects.filter(is_active=True)
    
    ethnic_analysis = processor.analyze_ethnic_classification(all_clothing)
    
    context = {
        'ethnic_analysis': ethnic_analysis,
    }
    return render(request, 'dashboard/ethnic_classification.html', context)
