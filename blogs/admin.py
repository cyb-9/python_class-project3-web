from django.contrib import admin

from .forms import BlogPostForm
from .models import BlogPost, Comment, Tag


@admin.register(BlogPost)
class BlogPostAdmin(admin.ModelAdmin):
    form = BlogPostForm
    list_display = ('title', 'owner', 'date_added')
    list_filter = ('date_added', 'owner')
    search_fields = ('title', 'text', 'owner__username')
    readonly_fields = ('date_added',)
    fields = ('title', 'text', 'tags', 'image', 'image_alt', 'date_added')

    def get_queryset(self, request):
        queryset = super().get_queryset(request).select_related('owner')
        if request.user.is_superuser:
            return queryset
        return queryset.filter(owner=request.user)

    def save_model(self, request, obj, form, change):
        # Assign authorship on creation; editing preserves the original author.
        if not change:
            obj.owner = request.user
        super().save_model(request, obj, form, change)

    def has_change_permission(self, request, obj=None):
        allowed = super().has_change_permission(request, obj)
        return allowed and (
            obj is None or request.user.is_superuser or obj.owner_id == request.user.pk
        )

    def has_delete_permission(self, request, obj=None):
        allowed = super().has_delete_permission(request, obj)
        return allowed and (
            obj is None or request.user.is_superuser or obj.owner_id == request.user.pk
        )


admin.site.register(Tag)


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('__str__', 'post', 'author', 'created_at')
    search_fields = ('text', 'post__title', 'author__username')
    list_select_related = ('post', 'author')

    def has_add_permission(self, request):
        return False
