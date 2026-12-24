from django.contrib import admin

from .models import BlogPost


@admin.register(BlogPost)
class BlogPostAdmin(admin.ModelAdmin):
    list_display = ('title', 'owner', 'date_added')
    list_filter = ('date_added', 'owner')
    search_fields = ('title', 'text', 'owner__username')
    readonly_fields = ('date_added',)
    fields = ('title', 'text', 'date_added')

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
