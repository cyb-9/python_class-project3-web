from io import BytesIO
from uuid import uuid4

from django import forms
from django.core.files.base import ContentFile
from django.core.files.uploadedfile import UploadedFile
from PIL import Image, ImageOps

from .models import BlogPost, Comment, Profile


def prepare_image(upload, max_edge):
    if not isinstance(upload, UploadedFile):
        return upload
    if upload.size > 5 * 1024 * 1024:
        raise forms.ValidationError('图片不能超过 5 MB。')
    try:
        with Image.open(upload, formats=['JPEG', 'PNG', 'WEBP']) as image:
            if image.width * image.height > 16_000_000 or getattr(image, 'is_animated', False):
                raise forms.ValidationError('请选择不超过 1600 万像素的静态图片。')
            image = ImageOps.exif_transpose(image)
            image.thumbnail((max_edge, max_edge))
            buffer = BytesIO()
            image.convert('RGBA').save(buffer, format='WEBP', quality=85)
    except (OSError, ValueError, Image.DecompressionBombError) as exc:
        raise forms.ValidationError('请选择可读取的 JPEG、PNG 或 WebP 图片。') from exc
    return ContentFile(buffer.getvalue(), name=f'{uuid4().hex}.webp')


class BlogPostForm(forms.ModelForm):
    """Authorship is assigned by the server."""

    image = forms.FileField(
        label='文章配图',
        required=False,
        help_text='可选一张 JPEG、PNG 或 WebP 图片，最大 5 MB。',
        widget=forms.ClearableFileInput(attrs={'accept': 'image/jpeg,image/png,image/webp'}),
    )

    class Meta:
        model = BlogPost
        fields = ['title', 'text', 'tags', 'image', 'image_alt']
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': '为这篇记录起一个标题'}),
            'text': forms.Textarea(attrs={'rows': 12, 'placeholder': '写下你的想法……'}),
            'tags': forms.CheckboxSelectMultiple,
            'image_alt': forms.TextInput(attrs={'placeholder': '例如：雨后教学楼前的银杏树'}),
        }

    def clean_image(self):
        return prepare_image(self.cleaned_data['image'], 1800)

    def clean(self):
        cleaned = super().clean()
        if cleaned.get('image') and not cleaned.get('image_alt'):
            self.add_error('image_alt', '请简短描述图片内容。')
        elif not cleaned.get('image'):
            cleaned['image_alt'] = ''
        return cleaned


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['text']
        widgets = {
            'text': forms.Textarea(attrs={'rows': 3, 'placeholder': '写下你的读后感'}),
        }


class ProfileForm(forms.ModelForm):
    avatar = forms.FileField(
        label='头像',
        required=False,
        help_text='JPEG、PNG 或 WebP，最大 5 MB。留空时使用名字的首字。',
        widget=forms.ClearableFileInput(attrs={'accept': 'image/jpeg,image/png,image/webp'}),
    )

    class Meta:
        model = Profile
        fields = ['nickname', 'avatar']
        help_texts = {'nickname': '公开显示，可留空使用登录用户名。'}

    def clean_avatar(self):
        return prepare_image(self.cleaned_data['avatar'], 512)
