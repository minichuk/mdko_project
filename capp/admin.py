from django.contrib import admin
from django.utils import timezone
from .models import Author, Tag, Article, Comment


@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'articles_count')
    search_fields = ('name', 'email')
    ordering = ('name',)

    @admin.display(description='Кол-во статей')
    def articles_count(self, obj):
        return obj.articles.count()


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ('name', 'articles_count')
    search_fields = ('name',)
    ordering = ('name',)

    @admin.display(description='Использован в статьях')
    def articles_count(self, obj):
        return obj.articles.count()


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    # 1. Список полей в таблице (включая связанное поле через FK)
    list_display = ('title', 'author', 'author_email', 'published_at', 'tags_list')
    # 2. Фильтры справа (внешний ключ, M2M, дата)
    list_filter = ('author', 'tags', 'published_at')
    # 3. Поиск по текстовым полям (включая связанное поле)
    search_fields = ('title', 'content', 'author__name')
    # 4. Сортировка
    ordering = ('-published_at',)
    # 5. Оптимизация FK и удобный поиск для связей
    list_select_related = ('author',)
    autocomplete_fields = ('author', 'tags')
    # 6. Поле только для чтения
    readonly_fields = ('published_at',)

    # 7. Группировка полей в форме редактирования
    fieldsets = (
        ('Основная информация', {
            'fields': ('title', 'author', 'content'),
        }),
        ('Классификация и метаданные', {
            'fields': ('tags', 'published_at'),
            'classes': ('collapse',),
        }),
    )

    # 8. Пользовательские действия (actions)
    actions = ('update_publish_date', 'clear_article_tags')

    @admin.display(description='Email автора', ordering='author__email')
    def author_email(self, obj):
        return obj.author.email

    @admin.display(description='Теги')
    def tags_list(self, obj):
        return ', '.join(t.name for t in obj.tags.all()) or '—'

    @admin.action(description='Обновить дату публикации на текущую')
    def update_publish_date(self, request, queryset):
        updated = queryset.update(published_at=timezone.now())
        self.message_user(request, f'Дата публикации обновлена для {updated} статей.')

    @admin.action(description='Очистить теги у выбранных статей')
    def clear_article_tags(self, request, queryset):
        for article in queryset:
            article.tags.clear()
        self.message_user(request, f'Теги очищены у {queryset.count()} статей.')


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('author_name', 'article', 'short_text', 'created_at')
    list_filter = ('created_at', 'article')
    search_fields = ('author_name', 'text', 'article__title')
    list_select_related = ('article',)
    autocomplete_fields = ('article',)
    readonly_fields = ('created_at',)

    @admin.display(description='Текст')
    def short_text(self, obj):
        return obj.text[:50] + ('...' if len(obj.text) > 50 else '')
