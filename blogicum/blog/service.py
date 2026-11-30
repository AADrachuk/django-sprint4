"""Вспомогательные функции приложения blog."""
from blog.constants import MAIN_PAGE_POSTS_LIMIT
from blog.models import Post
from django.core.paginator import Paginator  # type: ignore
from django.db.models import Count  # type: ignore
from django.utils import timezone  # type: ignore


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


def get_page_obj(queryset, request):
    """Деление queryset на страницы."""
    paginator = Paginator(queryset, MAIN_PAGE_POSTS_LIMIT)
    page_number = request.GET.get('page', 1)
    return paginator.get_page(page_number)
