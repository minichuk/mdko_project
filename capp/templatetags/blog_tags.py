import math
from django import template
from django.db.models import Count
from capp.models import Article, Tag

register = template.Library()


# 1. Simple Tag — возвращает общее количество статей
@register.simple_tag
def total_articles():
    return Article.objects.count()


# 2. Inclusion Tag — рендерит виджет популярных статей (по числу комментариев)
@register.inclusion_tag('capp/tags/popular_articles.html')
def show_popular_articles(count=5):
    articles = (
        Article.objects
        .annotate(comments_count=Count('comments'))
        .order_by('-comments_count', '-published_at')[:count]
    )
    return {'popular_articles': articles}


# 3. Inclusion Tag с контекстом — облако тегов для фильтрации
@register.inclusion_tag('capp/tags/tag_cloud.html', takes_context=True)
def show_tag_cloud(context):
    return {
        'tags': Tag.objects.annotate(articles_count=Count('articles')),
        'selected_tag': context.get('selected_tag', ''),
    }


# 4. Custom Filter — расчёт примерного времени чтения текста (в минутах)
@register.filter
def reading_time(text):
    if not text:
        return '1 мин. чтения'
    words = len(str(text).split())
    minutes = max(1, math.ceil(words / 150))  # ~150 слов в минуту
    return f'{minutes} мин. чтения'
