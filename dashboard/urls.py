from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.dashboard_index, name='index'),
    path('analysis/', views.data_analysis, name='data_analysis'),
    path('price-distribution/', views.price_distribution, name='price_distribution'),
    path('region-analysis/', views.region_analysis, name='region_analysis'),
    path('ethnic-classification/', views.ethnic_classification, name='ethnic_classification'),
]
