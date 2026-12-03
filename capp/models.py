from django.db import models


class Author(models.Model):
    name = models.CharField('Имя', max_length=150)
    email = models.EmailField('Email', unique=True)
    biography = models.TextField('Биография', blank=True, default='')

    class Meta:
        verbose_name = 'Автор'
        verbose_name_plural = 'Авторы'
        ordering = ['name']

    def __str__(self):
        return self.name


class Tag(models.Model):
    name = models.CharField('Название', max_length=50, unique=True)

    class Meta:
        verbose_name = 'Тег'
        verbose_name_plural = 'Теги'
        ordering = ['name']

    def __str__(self):
        return f'#{self.name}'


class Article(models.Model):
    title = models.CharField('Заголовок', max_length=250)
    content = models.TextField('Текст статьи')
    published_at = models.DateTimeField('Дата публикации', auto_now_add=True)
    author = models.ForeignKey(
        Author,
        on_delete=models.PROTECT,       # запрет удаления автора, пока у него есть статьи
        related_name='articles',
        verbose_name='Автор',
    )
    tags = models.ManyToManyField(
        Tag,
        related_name='articles',
        verbose_name='Теги',
        blank=True,
    )

    class Meta:
        verbose_name = 'Статья'
        verbose_name_plural = 'Статьи'
        ordering = ['-published_at']

    def __str__(self):
        return self.title


class Comment(models.Model):
    article = models.ForeignKey(
        Article,
        on_delete=models.CASCADE,       # при удалении статьи удаляются и её комментарии
        related_name='comments',
        verbose_name='Статья',
    )
    author_name = models.CharField('Автор комментария', max_length=100)
    text = models.TextField('Текст комментария')
    created_at = models.DateTimeField('Дата добавления', auto_now_add=True)

    class Meta:
        verbose_name = 'Комментарий'
        verbose_name_plural = 'Комментарии'
        ordering = ['created_at']

    def __str__(self):
        return f'Комментарий от {self.author_name} к «{self.article.title}»'
