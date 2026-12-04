# capp/urls.py
from django.urls import path
from . import views

app_name = 'capp'

urlpatterns = [
    path('', views.index, name='index'),
    path('articles/', views.ArticleListView.as_view(), name='article_list'),
    path('articles/new/', views.ArticleCreateView.as_view(), name='article_create'),
    path('articles/<int:pk>/', views.ArticleDetailView.as_view(), name='article_detail'),
    path('comments/create/', views.comment_create, name='comment_create'),
]
