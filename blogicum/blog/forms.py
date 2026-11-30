"""Формы приложения blog."""
from blog.models import Comment, Post  # type: ignore
from django import forms  # type: ignore
from django.contrib.auth.forms import UserChangeForm  # type: ignore
from django.contrib.auth.forms import UserCreationForm  # type: ignore
from django.contrib.auth.models import User  # type: ignore


class RegistrationForm(UserCreationForm):
    """Форма регистрации пользователя"""

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'first_name', 'last_name', 'email')


class UserProfileForm(UserChangeForm):
    """Форма редактирования профиля пользователя."""

    password = None

    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email')


class PostForm(forms.ModelForm):
    """Форма создания и редактирования публикации."""

    class Meta:
        model = Post
        exclude = ('author',)
        widgets = {
            'pub_date': forms.DateTimeInput(
                attrs={'type': 'datetime-local'},
                format='%Y-%m-%dT%H:%M',
            ),
        }


class CommentForm(forms.ModelForm):
    """Форма комментария к публикации."""

    class Meta:
        model = Comment
        fields = ('text',)
        widgets = {
            'text': forms.Textarea(
                attrs={
                    'class': 'form-control',
                    'rows': 4,
                    'placeholder': 'Оставить комментарий...',
                }
            ),
        }
