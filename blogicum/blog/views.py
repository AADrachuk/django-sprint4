"""Функция-обработчики для приложения blog."""
from django.contrib.auth.decorators import login_required  # type: ignore
from django.contrib.auth.models import User  # type: ignore
from django.core.paginator import Paginator  # type: ignore
from django.db.models import Count  # type: ignore
from django.http import Http404  # type: ignore
from django.shortcuts import (  # type: ignore
    get_object_or_404,  # type: ignore
    redirect,  # type: ignore
    render,  # type: ignore
)
from django.utils import timezone  # type: ignore

from blog.constants import MAIN_PAGE_POSTS_LIMIT
from blog.forms import RegistrationForm, UserProfileForm, PostForm, CommentForm
from blog.models import Category, Post, Comment


def get_queryset(queryset=None):
    """Формирование queryset опубликованных постов с фильтрами."""
    return (queryset or Post.objects).select_related(
        'category',
        'location',
        'author'
    ).annotate(comment_count=Count('comments')
               ).filter(
        is_published=True,
        pub_date__lte=timezone.now(),
        category__is_published=True,
    ).order_by('-pub_date')


def index(request):
    """Функция-обработчик на главную."""
    posts = get_queryset()
    paginator = Paginator(posts, MAIN_PAGE_POSTS_LIMIT)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)
    context = {'page_obj': page_obj}
    return render(request, 'blog/index.html', context)


def post_detail(request, post_id):
    """Функция-обработчик с конкретным постом."""
    post = get_object_or_404(
        Post.objects.select_related('category', 'location', 'author'),
        pk=post_id,
    )
    is_author = request.user == post.author
    if not is_author and (
        not post.is_published
        or post.pub_date > timezone.now()
        or not post.category.is_published
    ):
        raise Http404('Пост не найден')
    comments = post.comments.select_related('author')
    form = CommentForm(request.POST or None)
    context = {
        'post': post,
        'comments': comments,
        'form': form,
    }
    return render(request, 'blog/detail.html', context)


def category_posts(request, category_slug):
    """Функция-обработчик для категорий постов."""
    category = get_object_or_404(
        Category,
        slug=category_slug,
        is_published=True
    )
    posts = get_queryset(category.posts.all()).order_by('-pub_date')
    paginator = Paginator(posts, MAIN_PAGE_POSTS_LIMIT)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)
    context = {
        'category': category,
        'page_obj': page_obj,
    }
    return render(request, 'blog/category.html', context)


def register(request):
    """Регистрация нового пользователя."""
    template = 'registration/registration_form.html'
    form = RegistrationForm(request.POST or None)
    context = {'form': form}
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('login')
    return render(request, template, context)


def profile(request, username):
    """Страница пользователя с его публикациями."""
    profile = get_object_or_404(User, username=username)
    is_owner = request.user == profile
    posts = profile.posts.all()
    if not is_owner:
        # отложенные и снятые с публикации видит только автор
        posts = posts.filter(is_published=True, pub_date__lte=timezone.now())
    posts = (posts.select_related('category', 'location', 'author')
             .annotate(comment_count=Count('comments'))
             .order_by('-pub_date'))
    paginator = Paginator(posts, MAIN_PAGE_POSTS_LIMIT)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)
    context = {
        'profile': profile,
        'is_owner': is_owner,
        'page_obj': page_obj,
    }
    return render(request, 'blog/profile.html', context)


@login_required
def edit_profile(request):
    """Редактирование профиля текущего пользователя."""
    template = 'blog/user.html'
    form = UserProfileForm(request.POST or None, instance=request.user)
    context = {'form': form}
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('blog:profile', request.user.username)
    return render(request, template, context)


@login_required
def create_post(request):
    """Создание новой публикации. Доступно авторизованному пользователю."""
    template = 'blog/create.html'
    form = PostForm(request.POST or None, files=request.FILES or None)
    context = {'form': form}
    if request.method == 'POST' and form.is_valid():
        post = form.save(commit=False)
        post.author = request.user
        post.save()
        return redirect('blog:profile', request.user.username)
    return render(request, template, context)


@login_required
def edit_post(request, post_id):
    """Редактирование публикации. Доступно только автору."""
    post = get_object_or_404(Post, pk=post_id)
    if post.author != request.user:
        return redirect('blog:post_detail', post_id=post_id)
    template = 'blog/create.html'
    form = PostForm(
        request.POST or None,
        files=request.FILES or None,
        instance=post,
    )
    context = {'form': form}
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('blog:post_detail', post_id=post_id)
    return render(request, template, context)


@login_required
def delete_post(request, post_id):
    """Удаление публикации. Доступно только автору."""
    post = get_object_or_404(Post, pk=post_id)
    if post.author != request.user:
        return redirect('blog:post_detail', post_id=post_id)
    if request.method == 'POST':
        post.delete()
    return redirect('blog:profile', request.user.username)


@login_required
def add_comment(request, post_id):
    """Добавление комментария. Доступно авторизованным пользователям."""
    post = get_object_or_404(
        Post,
        pk=post_id,
        is_published=True,
        pub_date__lte=timezone.now(),
    )
    if request.method == 'POST':
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.author = request.user
            comment.post = post
            comment.save()
    return redirect('blog:post_detail', post_id=post_id)


@login_required
def edit_comment(request, post_id, comment_id):
    """Редактирование комментария. Доступно только автору."""
    comment = get_object_or_404(
        Comment,
        pk=comment_id,
        post__is_published=True,
        post__pub_date__lte=timezone.now(),
        post__category__is_published=True,
    )
    if comment.author != request.user:
        return redirect('blog:post_detail', post_id=post_id)
    form = CommentForm(request.POST or None, instance=comment)
    context = {'comment': comment, 'form': form}
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('blog:post_detail', post_id=post_id)
    return render(request, 'blog/comment.html', context)


@login_required
def delete_comment(request, post_id, comment_id):
    """Удаление комментария. Доступно только автору."""
    comment = get_object_or_404(
        Comment,
        pk=comment_id,
        post__is_published=True,
        post__pub_date__lte=timezone.now(),
        post__category__is_published=True,
    )
    if comment.author != request.user:
        return redirect('blog:post_detail', post_id=post_id)
    if request.method == 'POST':
        comment.delete()
        return redirect('blog:post_detail', post_id=post_id)
    return render(request, 'blog/comment.html', {'comment': comment})
