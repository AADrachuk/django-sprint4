"""Формы приложения blog."""
from django import forms  # type: ignore
from django.contrib.auth.forms import (  # type: ignore
    UserCreationForm,  # type: ignore
    UserChangeForm,  # type: ignore
)
from django.contrib.auth.models import User  # type: ignore
from blog.models import Post, Comment  # type: ignore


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
        fields = (
            'title',
            'text',
            'image',
            'pub_date',
            'category',
            'location',
        )
        widgets = {
            'pub_date': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        }


class CommentForm(forms.ModelForm):
    """Форма комментария к публикации."""

    class Meta:
        model = Comment
        fields = ('text',)
