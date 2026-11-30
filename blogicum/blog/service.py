"""Вспомогательные функции приложения blog."""
from blog.constants import MAIN_PAGE_POSTS_LIMIT
from blog.models import Post
from django.core.paginator import Paginator  # type: ignore
from django.db.models import Count  # type: ignore
from django.utils import timezone  # type: ignore


def get_queryset(queryset=None, *, filter_published=True, with_comments=True):
    """Формирование queryset опубликованных постов с фильтрами."""
    queryset = queryset or Post.objects
    if filter_published:
        queryset = queryset.filter(
            is_published=True,
            pub_date__lte=timezone.now(),
            category__is_published=True,
        )
    if with_comments:
        queryset = queryset.annotate(comment_count=Count('comments'))
    return queryset.select_related(
        'category',
        'location',
        'author',
    ).order_by('-pub_date')


def get_page_obj(queryset, request):
    """Деление queryset на страницы."""
    paginator = Paginator(queryset, MAIN_PAGE_POSTS_LIMIT)
    page_number = request.GET.get('page', 1)
    return paginator.get_page(page_number)
