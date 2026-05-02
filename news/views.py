from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Count
from django.utils import timezone
from .models import NewsArticle, NewsCategory, NewsComment, NewsLike
from .forms import NewsArticleForm, NewsCategoryForm, NewsCommentForm, NewsFilterForm

def news_list(request):
    articles = NewsArticle.objects.filter(status='published')
    form = NewsFilterForm(request.GET)
    
    if form.is_valid():
        category = form.cleaned_data.get('category')
        keyword = form.cleaned_data.get('keyword')
        sort_by = form.cleaned_data.get('sort_by')
        
        if category:
            articles = articles.filter(category=category)
        if keyword:
            articles = articles.filter(
                Q(title__icontains=keyword) |
                Q(summary__icontains=keyword) |
                Q(tags__icontains=keyword)
            )
        if sort_by:
            articles = articles.order_by(sort_by)
        else:
            articles = articles.order_by('-publish_date')
    else:
        articles = articles.order_by('-publish_date')
    
    paginator = Paginator(articles, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    featured_articles = NewsArticle.objects.filter(
        status='published',
        is_featured=True
    ).order_by('-publish_date')[:5]
    
    categories = NewsCategory.objects.annotate(
        article_count=Count('articles', filter=Q(articles__status='published'))
    )
    
    context = {
        'articles': page_obj,
        'page_obj': page_obj,
        'form': form,
        'featured_articles': featured_articles,
        'categories': categories,
    }
    return render(request, 'news/list.html', context)

def news_detail(request, article_id):
    article = get_object_or_404(NewsArticle, id=article_id, status='published')
    
    article.view_count += 1
    article.save(update_fields=['view_count'])
    
    comments = article.comments.filter(is_approved=True, parent__isnull=True)
    comment_form = NewsCommentForm()
    
    is_liked = False
    if request.user.is_authenticated:
        is_liked = NewsLike.objects.filter(article=article, user=request.user).exists()
    
    related_articles = NewsArticle.objects.filter(
        status='published',
        category=article.category
    ).exclude(id=article.id)[:4]
    
    context = {
        'article': article,
        'comments': comments,
        'comment_form': comment_form,
        'is_liked': is_liked,
        'related_articles': related_articles,
    }
    return render(request, 'news/detail.html', context)

@login_required
def news_comment(request, article_id):
    article = get_object_or_404(NewsArticle, id=article_id, status='published')
    
    if request.method == 'POST':
        form = NewsCommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.article = article
            comment.user = request.user
            
            parent_id = request.POST.get('parent_id')
            if parent_id:
                parent = get_object_or_404(NewsComment, id=parent_id)
                comment.parent = parent
            
            comment.save()
            
            article.comment_count += 1
            article.save(update_fields=['comment_count'])
            
            messages.success(request, '评论发表成功')
        else:
            messages.error(request, '评论发表失败，请检查内容')
    
    return redirect('news:detail', article_id=article_id)

@login_required
def toggle_like(request, article_id):
    article = get_object_or_404(NewsArticle, id=article_id, status='published')
    like, created = NewsLike.objects.get_or_create(article=article, user=request.user)
    
    if not created:
        like.delete()
        article.like_count -= 1
        messages.success(request, '已取消点赞')
    else:
        article.like_count += 1
        messages.success(request, '点赞成功')
    
    article.save(update_fields=['like_count'])
    return redirect('news:detail', article_id=article_id)

def category_list(request):
    categories = NewsCategory.objects.annotate(
        article_count=Count('articles', filter=Q(articles__status='published'))
    ).order_by('sort_order')
    
    context = {
        'categories': categories,
    }
    return render(request, 'news/category_list.html', context)

def category_detail(request, category_id):
    category = get_object_or_404(NewsCategory, id=category_id)
    articles = NewsArticle.objects.filter(
        category=category,
        status='published'
    ).order_by('-publish_date')
    
    paginator = Paginator(articles, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'category': category,
        'articles': page_obj,
        'page_obj': page_obj,
    }
    return render(request, 'news/category_detail.html', context)

@login_required
def admin_news_list(request):
    if not request.user.is_admin():
        messages.error(request, '您没有权限访问此页面')
        return redirect('news:list')
    
    articles = NewsArticle.objects.all().select_related('category', 'author')
    
    paginator = Paginator(articles, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'articles': page_obj,
        'page_obj': page_obj,
    }
    return render(request, 'news/admin_list.html', context)

@login_required
def admin_news_create(request):
    if not request.user.is_admin():
        messages.error(request, '您没有权限访问此页面')
        return redirect('news:list')
    
    if request.method == 'POST':
        form = NewsArticleForm(request.POST, request.FILES)
        if form.is_valid():
            article = form.save(commit=False)
            article.author = request.user
            if article.status == 'published' and not article.publish_date:
                article.publish_date = timezone.now()
            article.save()
            messages.success(request, '资讯创建成功')
            return redirect('news:admin_detail', article_id=article.id)
    else:
        form = NewsArticleForm()
    
    context = {
        'form': form,
        'is_edit': False,
    }
    return render(request, 'news/admin_form.html', context)

@login_required
def admin_news_edit(request, article_id):
    if not request.user.is_admin():
        messages.error(request, '您没有权限访问此页面')
        return redirect('news:list')
    
    article = get_object_or_404(NewsArticle, id=article_id)
    
    if request.method == 'POST':
        form = NewsArticleForm(request.POST, request.FILES, instance=article)
        if form.is_valid():
            article = form.save(commit=False)
            if article.status == 'published' and not article.publish_date:
                article.publish_date = timezone.now()
            article.save()
            messages.success(request, '资讯更新成功')
            return redirect('news:admin_detail', article_id=article.id)
    else:
        form = NewsArticleForm(instance=article)
    
    context = {
        'form': form,
        'article': article,
        'is_edit': True,
    }
    return render(request, 'news/admin_form.html', context)

@login_required
def admin_news_detail(request, article_id):
    if not request.user.is_admin():
        messages.error(request, '您没有权限访问此页面')
        return redirect('news:list')
    
    article = get_object_or_404(NewsArticle, id=article_id)
    
    context = {
        'article': article,
    }
    return render(request, 'news/admin_detail.html', context)
