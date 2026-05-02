from django.urls import path
from . import views

app_name = 'news'

urlpatterns = [
    path('', views.news_list, name='list'),
    path('detail/<int:article_id>/', views.news_detail, name='detail'),
    
    path('comment/<int:article_id>/', views.news_comment, name='comment'),
    path('like/<int:article_id>/', views.toggle_like, name='toggle_like'),
    
    path('categories/', views.category_list, name='category_list'),
    path('categories/<int:category_id>/', views.category_detail, name='category_detail'),
    
    path('admin/', views.admin_news_list, name='admin_list'),
    path('admin/create/', views.admin_news_create, name='admin_create'),
    path('admin/edit/<int:article_id>/', views.admin_news_edit, name='admin_edit'),
    path('admin/detail/<int:article_id>/', views.admin_news_detail, name='admin_detail'),
]
