from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.db.models import Q
from django.contrib import messages
from django.views.decorators.http import require_POST
from .models import Article, Author, Tag, Comment
from .forms import ArticleFilterForm, ArticleForm, CommentForm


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
    """Список всех статей с GET-фильтрацией через ArticleFilterForm и пагинацией."""
    model = Article
    template_name = 'capp/article_list.html'
    context_object_name = 'articles'
    paginate_by = 6

    def get_queryset(self):
        qs = (
            super().get_queryset()
            .select_related('author')
            .prefetch_related('tags', 'comments')
        )
        self.filter_form = ArticleFilterForm(self.request.GET or None)

        if self.filter_form.is_valid():
            data = self.filter_form.cleaned_data

            if data.get('q'):
                qs = qs.filter(
                    Q(title__icontains=data['q']) | Q(content__icontains=data['q'])
                )
            if data.get('author'):
                qs = qs.filter(author=data['author'])
            if data.get('tag'):
                qs = qs.filter(tags=data['tag'])
            if data.get('date_from'):
                qs = qs.filter(published_at__date__gte=data['date_from'])
            if data.get('date_to'):
                qs = qs.filter(published_at__date__lte=data['date_to'])

        return qs.distinct()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['filter_form'] = getattr(
            self, 'filter_form', ArticleFilterForm(self.request.GET or None)
        )
        context['selected_tag'] = self.request.GET.get('tag', '')

        query_params = self.request.GET.copy()
        query_params.pop('page', None)
        context['query_string'] = query_params.urlencode()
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

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['comment_form'] = CommentForm()
        return context


class ArticleCreateView(CreateView):
    """Создание новой статьи (POST) с валидацией ArticleForm и уведомлением."""
    model = Article
    form_class = ArticleForm
    template_name = 'capp/article_form.html'
    success_url = reverse_lazy('capp:article_list')

    def form_valid(self, form):
        messages.success(self.request, f'Статья «{form.instance.title}» успешно опубликована!')
        return super().form_valid(form)


class ArticleUpdateView(UpdateView):
    """Редактирование существующей статьи (POST)."""
    model = Article
    form_class = ArticleForm
    template_name = 'capp/article_form.html'

    def get_success_url(self):
        return reverse_lazy('capp:article_detail', kwargs={'pk': self.object.pk})

    def form_valid(self, form):
        messages.success(self.request, f'Изменения в статье «{form.instance.title}» сохранены.')
        return super().form_valid(form)


class ArticleDeleteView(DeleteView):
    """Удаление статьи с подтверждением через POST-запрос."""
    model = Article
    template_name = 'capp/article_confirm_delete.html'
    success_url = reverse_lazy('capp:article_list')

    def form_valid(self, form):
        messages.warning(self.request, f'Статья «{self.object.title}» была удалена.')
        return super().form_valid(form)


@require_POST
def comment_create(request):
    """Добавление комментария к статье через CommentForm (POST)."""
    article_id = request.POST.get('article_id')
    article = get_object_or_404(Article, pk=article_id)
    form = CommentForm(request.POST)

    if form.is_valid():
        comment = form.save(commit=False)
        comment.article = article
        comment.save()
        messages.success(request, 'Ваш комментарий добавлен!')
    else:
        for errors in form.errors.values():
            for error in errors:
                messages.error(request, error)

    return redirect('capp:article_detail', pk=article.pk)
