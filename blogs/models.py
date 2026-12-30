from django.conf import settings
from django.db import models


class Profile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='profile',
    )
    nickname = models.CharField('昵称', max_length=40, blank=True)
    avatar = models.ImageField('头像', upload_to='avatars/%Y/%m/', blank=True)


class Tag(models.Model):
    name = models.CharField('标签名称', max_length=40, unique=True)

    class Meta:
        ordering = ['name']
        verbose_name = '文章标签'
        verbose_name_plural = '文章标签'

    def __str__(self):
        return self.name


class BlogPost(models.Model):
    """A public blog post with a required author."""

    title = models.CharField('标题', max_length=200)
    text = models.TextField('正文')
    tags = models.ManyToManyField(Tag, blank=True, related_name='posts', verbose_name='标签')
    image = models.ImageField('文章配图', upload_to='posts/%Y/%m/', blank=True)
    image_alt = models.CharField('图片描述', max_length=160, blank=True)
    date_added = models.DateTimeField('创建时间', auto_now_add=True)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='blog_posts',
        verbose_name='作者',
    )

    class Meta:
        ordering = ['date_added', 'pk']
        verbose_name = '博客文章'
        verbose_name_plural = '博客文章'

    def __str__(self):
        return self.title


class Favorite(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    post = models.ForeignKey(BlogPost, on_delete=models.CASCADE, related_name='favorites')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['user', 'post'], name='unique_post_favorite'),
        ]


class Like(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    post = models.ForeignKey(BlogPost, on_delete=models.CASCADE, related_name='likes')

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['user', 'post'], name='unique_post_like'),
        ]


class Comment(models.Model):
    post = models.ForeignKey(BlogPost, on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    text = models.CharField('评论正文', max_length=500)
    created_at = models.DateTimeField('发布时间', auto_now_add=True)

    class Meta:
        ordering = ['created_at', 'pk']
        verbose_name = '文章评论'
        verbose_name_plural = '文章评论'

    def __str__(self):
        return self.text[:40]
