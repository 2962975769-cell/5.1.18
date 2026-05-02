from django.urls import path
from . import views

app_name = 'clothing'

urlpatterns = [
    path('', views.home, name='home'),
    
    path('list/', views.clothing_list, name='list'),
    path('detail/<int:item_id>/', views.clothing_detail, name='detail'),
    
    path('favorites/toggle/<int:item_id>/', views.toggle_favorite, name='toggle_favorite'),
    path('favorites/', views.favorite_list, name='favorite_list'),
    
    path('ethnic-groups/', views.ethnic_group_list, name='ethnic_group_list'),
    path('ethnic-groups/<int:ethnic_id>/', views.ethnic_group_detail, name='ethnic_group_detail'),
    
    path('categories/', views.category_list, name='category_list'),
    path('categories/<int:category_id>/', views.category_detail, name='category_detail'),
    
    path('admin/', views.admin_clothing_list, name='admin_list'),
    path('admin/create/', views.admin_clothing_create, name='admin_create'),
    path('admin/edit/<int:item_id>/', views.admin_clothing_edit, name='admin_edit'),
    path('admin/detail/<int:item_id>/', views.admin_clothing_detail, name='admin_detail'),
]
