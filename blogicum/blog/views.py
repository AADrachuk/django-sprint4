"""Функция-обработчики для приложения blog."""
from django.contrib.auth import get_user_model  # type: ignore
from django.contrib.auth.decorators import login_required  # type: ignore
from django.http import Http404  # type: ignore
from django.shortcuts import get_object_or_404  # type: ignore
from django.shortcuts import redirect  # type: ignore
from django.shortcuts import render  # type: ignore
from django.utils import timezone  # type: ignore


from blog.forms import CommentForm, PostForm, RegistrationForm, UserProfileForm
from blog.models import Category, Comment, Post
from blog.service import get_page_obj, get_queryset

User = get_user_model()


def index(request):
    """Функция-обработчик на главную."""
    page_obj = get_page_obj(get_queryset(), request)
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
    context = {
        'post': post,
        'comments': comments,
        'form': CommentForm(),
    }
    return render(request, 'blog/detail.html', context)


def category_posts(request, category_slug):
    """Функция-обработчик для категорий постов."""
    category = get_object_or_404(
        Category,
        slug=category_slug,
        is_published=True
    )
    page_obj = get_page_obj(get_queryset(category.posts.all()), request)
    context = {
        'category': category,
        'page_obj': page_obj,
    }
    return render(request, 'blog/category.html', context)


def register(request):
    """Регистрация нового пользователя."""
    form = RegistrationForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect('login')
    return render(
        request,
        'registration/registration_form.html',
        {'form': form}
    )


def profile(request, username):
    """Страница пользователя с его публикациями."""
    profile = get_object_or_404(User, username=username)
    posts = get_queryset(
        profile.posts.all(),
        filter_published=(request.user != profile),
    )
    page_obj = get_page_obj(posts, request)
    context = {
        'profile': profile,
        'page_obj': page_obj,
    }
    return render(request, 'blog/profile.html', context)


@login_required
def edit_profile(request):
    """Редактирование профиля текущего пользователя."""
    form = UserProfileForm(request.POST or None, instance=request.user)
    context = {'form': form}
    if form.is_valid():
        form.save()
        return redirect('blog:profile', request.user.username)
    return render(request, 'blog/user.html', context)


@login_required
def create_post(request):
    """Создание новой публикации. Доступно авторизованному пользователю."""
    template = 'blog/create.html'
    form = PostForm(request.POST or None, files=request.FILES or None)
    context = {'form': form}
    if form.is_valid():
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
    form = PostForm(
        request.POST or None,
        files=request.FILES or None,
        instance=post,
    )
    context = {'form': form}
    if form.is_valid():
        form.save()
        return redirect('blog:post_detail', post_id=post_id)
    return render(request, 'blog/create.html', context)


@login_required
def delete_post(request, post_id):
    """Удаление публикации. Доступно только автору."""
    post = get_object_or_404(Post, pk=post_id)
    if post.author != request.user:
        return redirect('blog:post_detail', post_id=post_id)
    if request.method == 'POST':
        post.delete()
        return redirect('blog:profile', request.user.username)
    form = PostForm(instance=post)
    return render(
        request,
        'blog/detail.html',
        {'post': post, 'form': form, 'confirm_delete': True}
    )


@login_required
def add_comment(request, post_id):
    """Добавление комментария. Доступно авторизованным пользователям."""
    post = get_object_or_404(
        get_queryset().filter(
            is_published=True,
            pub_date__lte=timezone.now(),
            category__is_published=True,
        ),
        pk=post_id,
    )
    form = CommentForm(request.POST or None)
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
    if form.is_valid():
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
