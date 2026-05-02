from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('users/', include('users.urls', namespace='users')),
    path('clothing/', include('clothing.urls', namespace='clothing')),
    path('news/', include('news.urls', namespace='news')),
    path('analytics/', include('analytics.urls', namespace='analytics')),
    path('dashboard/', include('dashboard.urls', namespace='dashboard')),
    path('', include('clothing.urls', namespace='home')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
