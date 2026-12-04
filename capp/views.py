from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import ListView, DetailView, CreateView
from django.urls import reverse_lazy
from django.db.models import Q
from django.views.decorators.http import require_POST
from .models import Article, Author, Tag, Comment


def index(request):
    """Главная страница: лента последних статей и общая статистика."""
    latest_articles = (
        Article.objects
        .select_related('author')
        .prefetch_related('tags')[:6]
    )
    context = {
        'latest_articles': latest_articles,
        'articles_count': Article.objects.count(),
        'authors_count': Author.objects.count(),
        'comments_count': Comment.objects.count(),
    }
    return render(request, 'capp/index.html', context)


class ArticleListView(ListView):
    """Список всех статей с фильтрацией по тегу, автору, поиску и пагинацией."""
    model = Article
    template_name = 'capp/article_list.html'
    context_object_name = 'articles'
    paginate_by = 6  # По 6 карточек на страницу (сетка 3x2)

    def get_queryset(self):
        qs = (
            super().get_queryset()
            .select_related('author')
            .prefetch_related('tags', 'comments')
        )
        # Поиск по заголовку или тексту (?q=...)
        q = self.request.GET.get('q', '').strip()
        if q:
            qs = qs.filter(Q(title__icontains=q) | Q(content__icontains=q))

        # Фильтрация по тегу (?tag=...) — обязательный маршрут из варианта
        tag_param = self.request.GET.get('tag', '').strip()
        if tag_param:
            if tag_param.isdigit():
                qs = qs.filter(tags__id=int(tag_param))
            else:
                qs = qs.filter(tags__name__iexact=tag_param)

        # Фильтрация по автору (?author=...)
        author_id = self.request.GET.get('author', '').strip()
        if author_id.isdigit():
            qs = qs.filter(author_id=int(author_id))

        return qs.distinct()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['tags'] = Tag.objects.all()
        context['authors'] = Author.objects.all()
        context['search_query'] = self.request.GET.get('q', '')
        context['selected_tag'] = self.request.GET.get('tag', '')
        context['selected_author'] = self.request.GET.get('author', '')
        return context


class ArticleDetailView(DetailView):
    """Детальная страница статьи с оптимизированной загрузкой комментариев и тегов."""
    model = Article
    template_name = 'capp/article_detail.html'
    context_object_name = 'article'

    def get_queryset(self):
        return (
            super().get_queryset()
            .select_related('author')
            .prefetch_related('tags', 'comments')
        )


class ArticleCreateView(CreateView):
    """CBV для создания новой статьи."""
    model = Article
    template_name = 'capp/article_form.html'
    fields = ['title', 'author', 'content', 'tags']
    success_url = reverse_lazy('capp:article_list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['authors'] = Author.objects.all()
        context['tags'] = Tag.objects.all()
        return context


@require_POST
def comment_create(request):
    """Добавление комментария к статье (POST-запрос из карточки статьи)."""
    article_id = request.POST.get('article_id')
    author_name = request.POST.get('author_name', '').strip()
    text = request.POST.get('text', '').strip()

    article = get_object_or_404(Article, pk=article_id)

    if author_name and text:
        Comment.objects.create(
            article=article,
            author_name=author_name,
            text=text,
        )

    return redirect('capp:article_detail', pk=article.pk)
