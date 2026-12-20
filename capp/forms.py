from django import forms
from django.core.exceptions import ValidationError
from .models import Author, Tag, Article, Comment


class ArticleFilterForm(forms.Form):
    """GET-форма для многокритериальной фильтрации списка статей."""
    q = forms.CharField(
        label='Поиск',
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Заголовок или текст статьи...',
        })
    )
    author = forms.ModelChoiceField(
        label='Автор',
        queryset=Author.objects.all(),
        required=False,
        empty_label='Все авторы',
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    tag = forms.ModelChoiceField(
        label='Тег',
        queryset=Tag.objects.all(),
        required=False,
        empty_label='Все теги',
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    date_from = forms.DateField(
        label='Дата от',
        required=False,
        widget=forms.DateInput(attrs={
            'type': 'date',
            'class': 'form-control',
        })
    )
    date_to = forms.DateField(
        label='Дата до',
        required=False,
        widget=forms.DateInput(attrs={
            'type': 'date',
            'class': 'form-control',
        })
    )


class ArticleForm(forms.ModelForm):
    """POST-форма создания и редактирования статьи на основе ModelForm."""
    class Meta:
        model = Article
        fields = ['title', 'author', 'content', 'tags']
        labels = {
            'title': 'Заголовок публикации',
            'author': 'Автор статьи',
            'content': 'Основной текст',
            'tags': 'Тематические теги',
        }
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Введите заголовок (минимум 5 символов)',
            }),
            'author': forms.Select(attrs={
                'class': 'form-select',
            }),
            'content': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 8,
                'placeholder': 'Напишите текст статьи (минимум 20 символов)...',
            }),
            'tags': forms.CheckboxSelectMultiple(),
        }

    def clean_title(self):
        """Валидация поля title: минимальная длина и запрет стоп-слов."""
        title = self.cleaned_data.get('title', '').strip()
        if len(title) < 5:
            raise ValidationError('Заголовок статьи должен содержать не менее 5 символов.')
        if 'тест' in title.lower():
            raise ValidationError('Заголовок не должен содержать техническое слово «тест».')
        return title

    def clean_content(self):
        """Валидация поля content: минимальный объём текста."""
        content = self.cleaned_data.get('content', '').strip()
        if len(content) < 20:
            raise ValidationError('Текст статьи слишком короткий (минимум 20 символов).')
        return content

    def clean(self):
        """Кросс-полевая валидация: заголовок и текст не должны совпадать."""
        cleaned_data = super().clean()
        title = cleaned_data.get('title', '').strip()
        content = cleaned_data.get('content', '').strip()
        if title and content and title.lower() == content.lower():
            raise ValidationError('Текст статьи не может полностью дублировать её заголовок.')
        return cleaned_data


class CommentForm(forms.ModelForm):
    """POST-форма добавления комментария к статье."""
    class Meta:
        model = Comment
        fields = ['author_name', 'text']
        labels = {
            'author_name': 'Ваше имя',
            'text': 'Текст комментария',
        }
        widgets = {
            'author_name': forms.TextInput(attrs={'class': 'form-control'}),
            'text': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

    def clean_text(self):
        text = self.cleaned_data.get('text', '').strip()
        if len(text) < 3:
            raise ValidationError('Комментарий должен содержать минимум 3 символа.')
        return text
