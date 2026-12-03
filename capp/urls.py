# capp/urls.py
from django.urls import path
from . import views

app_name = 'capp'

urlpatterns = [
    path('', views.index, name='index'),                                  # Главная (лента статей)
    path('articles/', views.article_list, name='article_list'),           # Список статей и фильтр ?tag=...
    path('articles/<int:pk>/', views.article_detail, name='article_detail'), # Детали статьи + комментарии
    path('comments/create/', views.comment_create, name='comment_create'),   # Добавление комментария (POST)
]
