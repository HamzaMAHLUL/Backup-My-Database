from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='container_list'), # Anasayfa
    path('container/<str:container_name>/', views.container_detail, name='container_detail'), # detay sayfası
    path('container/<str:container_name>/download/<str:filename>/', views.download_backup, name='download_backup'),
    path('container/<str:container_name>/backup_now/', views.backup_now, name='backup_now'), # hemen yedekle
]
