from django.contrib import admin  # type: ignore
from django.utils.html import format_html  # type: ignore

from blog.models import Category, Comment, Location, Post


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('title', 'slug', 'is_published')


@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    list_display = ('name', 'is_published')


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = (
        'title',
        'pub_date',
        'author',
        'category',
        'is_published',
        'get_image'
    )

    @admin.display(description='Изображение')
    def get_image(self, obj):
        """Миниатюра изображения поста для списка в панели администратора."""
        if obj.image:
            return format_html(
                '<img src="{}" width="80" height="80" />', obj.image.url
            )
        return None


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('text', 'author', 'post', 'created')
    list_filter = ('created', 'author')
    search_fields = ('text', 'author__username')
