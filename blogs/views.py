from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from .forms import BlogPostForm
from .models import BlogPost


def index(request):
    posts = BlogPost.objects.select_related('owner').all()
    return render(request, 'blogs/index.html', {'posts': posts})


@require_http_methods(['GET', 'POST'])
def register(request):
    if request.user.is_authenticated:
        return redirect('blogs:index')
    form = UserCreationForm(request.POST if request.method == 'POST' else None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, '注册成功，欢迎开始写作！')
        return redirect('blogs:index')
    return render(request, 'blogs/register.html', {'form': form})


@login_required
@require_http_methods(['GET', 'POST'])
def new_post(request):
    form = BlogPostForm(request.POST if request.method == 'POST' else None)
    if request.method == 'POST' and form.is_valid():
        post = form.save(commit=False)
        post.owner = request.user
        post.save()
        messages.success(request, '文章已发布。')
        return redirect('blogs:index')
    return render(request, 'blogs/post_form.html', {'form': form, 'editing': False})


@login_required
@require_http_methods(['GET', 'POST'])
def edit_post(request, post_id):
    post = get_object_or_404(BlogPost, pk=post_id)
    # Check ownership before binding or processing either GET or POST forms.
    if post.owner_id != request.user.pk:
        raise PermissionDenied('只能编辑自己的文章。')
    form = BlogPostForm(
        request.POST if request.method == 'POST' else None, instance=post,
    )
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, '文章已更新。')
        return redirect('blogs:index')
    return render(request, 'blogs/post_form.html', {'form': form, 'editing': True})
