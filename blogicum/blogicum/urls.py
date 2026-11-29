from django.contrib import admin  # type: ignore
from django.urls import include, path  # type: ignore

from blog import views as blog_views

urlpatterns = [
    path('admin/', admin.site.urls),

    # страницы аутентификации
    path('auth/', include('django.contrib.auth.urls')),
    path('auth/registration/', blog_views.register, name='registration'),

    path('pages/', include('pages.urls')),
    path('', include('blog.urls')),
]

handler403 = 'pages.views.csrf_failure'
handler404 = 'pages.views.page_not_found'
handler500 = 'pages.views.server_error'
