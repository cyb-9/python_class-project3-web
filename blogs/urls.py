from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

app_name = 'blogs'

urlpatterns = [
    path('', views.index, name='index'),
    path('accounts/register/', views.register, name='register'),
    path('accounts/login/', auth_views.LoginView.as_view(
        template_name='blogs/login.html',
    ), name='login'),
    path('accounts/logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('posts/new/', views.new_post, name='new_post'),
    path('posts/<int:post_id>/edit/', views.edit_post, name='edit_post'),
]
