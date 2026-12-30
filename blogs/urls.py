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
    path('posts/<int:post_id>/', views.post_detail, name='post_detail'),
    path('posts/<int:post_id>/edit/', views.edit_post, name='edit_post'),
    path('posts/<int:post_id>/favorite/', views.update_favorite, name='update_favorite'),
    path('posts/<int:post_id>/like/', views.update_like, name='update_like'),
    path('posts/<int:post_id>/comments/', views.add_comment, name='add_comment'),
    path('posts/<int:post_id>/comments/<int:comment_id>/delete/', views.delete_comment, name='delete_comment'),
    path('me/posts/', views.my_posts, name='my_posts'),
    path('me/favorites/', views.favorites, name='favorites'),
    path('me/profile/', views.profile, name='profile'),
    path('me/profile/password/', views.AccountPasswordChangeView.as_view(), name='password_change'),
]
