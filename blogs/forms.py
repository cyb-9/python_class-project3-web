from django import forms

from .models import BlogPost


class BlogPostForm(forms.ModelForm):
    """Only content is editable; authorship is assigned by the server."""

    class Meta:
        model = BlogPost
        fields = ['title', 'text']
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': '为这篇记录起一个标题'}),
            'text': forms.Textarea(attrs={'rows': 12, 'placeholder': '写下你的想法……'}),
        }
