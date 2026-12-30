from urllib.parse import urlencode

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.views import PasswordChangeView
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import Count, Exists, OuterRef, Q, Subquery
from django.db.models.functions import Coalesce
from django.http import HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.views.decorators.http import require_http_methods, require_POST

from .forms import BlogPostForm, CommentForm, ProfileForm
from .models import BlogPost, Comment, Favorite, Like, Profile, Tag


def _posts_with_activity(user):
    def count_for(model):
        counts = model.objects.filter(post=OuterRef('pk')).order_by().values('post')
        return Coalesce(Subquery(counts.annotate(total=Count('pk')).values('total')), 0)

    posts = BlogPost.objects.select_related('owner__profile').annotate(
        like_count=count_for(Like),
        favorite_count=count_for(Favorite),
        comment_count=count_for(Comment),
    )
    if user.is_authenticated:
        posts = posts.annotate(liked=Exists(Like.objects.filter(user=user, post=OuterRef('pk'))))
    return posts


def index(request):
    posts = _posts_with_activity(request.user).prefetch_related('tags').order_by('date_added', 'pk')
    query = request.GET.get('q', '').strip()[:120]
    tag_id = request.GET.get('tag', '')
    tags = list(Tag.objects.all())
    selected_tag = next((tag for tag in tags if str(tag.pk) == tag_id), None)
    if query:
        posts = posts.filter(
            Q(title__icontains=query) | Q(text__icontains=query)
            | Q(owner__username__icontains=query) | Q(owner__profile__nickname__icontains=query)
        )
    if selected_tag:
        posts = posts.filter(tags=selected_tag)
    return render(request, 'blogs/index.html', {
        'posts': posts, 'query': query, 'tags': tags, 'selected_tag': selected_tag,
        'show_activity': True,
    })


def _render_detail(request, post, form=None, status=200):
    detail_path = reverse('blogs:post_detail', args=[post.pk])
    return render(request, 'blogs/detail.html', {
        'post': post,
        'share_url': request.build_absolute_uri(detail_path),
        'comment_form': form if form is not None else CommentForm(),
        'comments': post.comments.select_related('author__profile'),
        'favorited': request.user.is_authenticated and post.favorites.filter(user=request.user).exists(),
    }, status=status)


def post_detail(request, post_id):
    post = get_object_or_404(_posts_with_activity(request.user), pk=post_id)
    return _render_detail(request, post)


@login_required
def my_posts(request):
    posts = request.user.blog_posts.select_related('owner__profile').prefetch_related('tags')
    return render(request, 'blogs/collection.html', {'posts': posts, 'is_favorites': False})


@login_required
def favorites(request):
    posts = BlogPost.objects.filter(favorites__user=request.user).select_related(
        'owner__profile'
    ).prefetch_related('tags').order_by('-favorites__created_at', '-pk')
    return render(request, 'blogs/collection.html', {'posts': posts, 'is_favorites': True})


@login_required
@require_POST
def update_favorite(request, post_id):
    post = get_object_or_404(BlogPost, pk=post_id)
    if request.POST.get('action') == 'remove':
        Favorite.objects.filter(user=request.user, post=post).delete()
    else:
        Favorite.objects.get_or_create(user=request.user, post=post)
    if request.POST.get('source') == 'collection':
        return redirect('blogs:favorites')
    return redirect('blogs:post_detail', post_id=post.pk)


@login_required
@require_POST
def add_comment(request, post_id):
    post = get_object_or_404(_posts_with_activity(request.user), pk=post_id)
    form = CommentForm(request.POST)
    if not form.is_valid():
        return _render_detail(request, post, form, status=400)
    comment = form.save(commit=False)
    comment.post = post
    comment.author = request.user
    comment.save()
    return redirect(reverse('blogs:post_detail', args=[post.pk]) + '#comments')


@login_required
@require_POST
def delete_comment(request, post_id, comment_id):
    comment = get_object_or_404(Comment, pk=comment_id, post_id=post_id)
    if comment.author_id != request.user.pk:
        raise PermissionDenied('只能删除自己的评论。')
    comment.delete()
    return redirect(reverse('blogs:post_detail', args=[post_id]) + '#comments')


@login_required
@require_POST
def update_like(request, post_id):
    post = get_object_or_404(BlogPost, pk=post_id)
    action = request.POST.get('action')
    if action == 'add':
        Like.objects.get_or_create(user=request.user, post=post)
    elif action == 'remove':
        Like.objects.filter(user=request.user, post=post).delete()
    else:
        return HttpResponseBadRequest('Invalid like action')
    if request.POST.get('source') == 'index':
        filters = {key: request.POST[key][:120] for key in ('q', 'tag') if request.POST.get(key)}
        query = '?' + urlencode(filters) if filters else ''
        return redirect(f"{reverse('blogs:index')}{query}#post-{post.pk}")
    return redirect('blogs:post_detail', post_id=post.pk)


@login_required
@require_http_methods(['GET', 'POST'])
def profile(request):
    if request.method == 'POST':
        account_profile, _ = Profile.objects.get_or_create(user=request.user)
        form = ProfileForm(request.POST, request.FILES, instance=account_profile)
        if form.is_valid():
            form.save()
            messages.success(request, '个人信息已保存。')
            return redirect('blogs:profile')
    else:
        form = ProfileForm(instance=getattr(request.user, 'profile', None))
    return render(request, 'blogs/profile.html', {'form': form})


class AccountPasswordChangeView(PasswordChangeView):
    template_name = 'blogs/password_change.html'
    success_url = reverse_lazy('blogs:profile')

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, '密码已修改。')
        return response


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
    form = BlogPostForm(
        request.POST if request.method == 'POST' else None,
        request.FILES if request.method == 'POST' else None,
    )
    if request.method == 'POST' and form.is_valid():
        post = form.save(commit=False)
        post.owner = request.user
        with transaction.atomic():
            post.save()
            form.save_m2m()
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
        request.POST if request.method == 'POST' else None,
        request.FILES if request.method == 'POST' else None,
        instance=post,
    )
    if request.method == 'POST' and form.is_valid():
        with transaction.atomic():
            form.save()
        messages.success(request, '文章已更新。')
        return redirect('blogs:index')
    return render(request, 'blogs/post_form.html', {'form': form, 'editing': True})
