from django.shortcuts import render

from .models import BlogPost


def index(request):
    posts = BlogPost.objects.select_related('owner').all()
    return render(request, 'blogs/index.html', {'posts': posts})
