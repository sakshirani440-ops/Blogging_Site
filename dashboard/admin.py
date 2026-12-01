from django.contrib import admin
from .models import Blog, BlogLike, BlogComment, BLOG_STATUS_CHOICES


@admin.register(Blog)
class BlogAdmin(admin.ModelAdmin):
    """
    Admin interface for managing blogs.
    Allows admins to view, edit, and approve/reject blogs.
    """
    list_display = ('title', 'author', 'status', 'created_at', 'views', 'comment_count')
    list_filter = ('status', 'created_at', 'category')
    search_fields = ('title', 'author__username', 'content')
    readonly_fields = ('slug', 'created_at', 'updated_at', 'views')
    
    fieldsets = (
        ('Blog Information', {
            'fields': ('title', 'slug', 'author', 'category', 'tags')
        }),
        ('Content', {
            'fields': ('content', 'featured_image')
        }),
        ('Status', {
            'fields': ('status', 'rejection_reason')
        }),
        ('Metadata', {
            'fields': ('views', 'created_at', 'updated_at', 'published_at')
        }),
    )
    
    def comment_count(self, obj):
        """Display number of comments on the blog"""
        return obj.comments.count()
    comment_count.short_description = 'Comments'
    
    actions = ['approve_blogs', 'reject_blogs_action']
    
    def approve_blogs(self, request, queryset):
        """Approve selected blogs"""
        updated = queryset.update(status='approved')
        self.message_user(request, f'{updated} blog(s) approved.')
    approve_blogs.short_description = 'Approve selected blogs'
    
    def reject_blogs_action(self, request, queryset):
        """Reject selected blogs"""
        updated = queryset.update(status='rejected')
        self.message_user(request, f'{updated} blog(s) rejected.')
    reject_blogs_action.short_description = 'Reject selected blogs'


@admin.register(BlogLike)
class BlogLikeAdmin(admin.ModelAdmin):
    """
    Admin interface for viewing blog likes.
    Shows which users have liked which blogs.
    """
    list_display = ('ip_address', 'blog', 'created_at')
    list_filter = ('created_at', 'blog__status')
    search_fields = ('ip_address', 'blog__title')
    readonly_fields = ('created_at',)


@admin.register(BlogComment)
class BlogCommentAdmin(admin.ModelAdmin):
    """
    Admin interface for managing blog comments.
    Allows admins to moderate and approve comments.
    """
    list_display = ('name','email', 'blog', 'is_approved', 'created_at')
    list_filter = ('is_approved', 'created_at')
    search_fields = ('name', 'email', 'content')
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        ('Comment Information', {
            'fields': ('blog', 'name', 'email', 'content')
        }),
        ('Metadata', {
            'fields': ('parent', 'created_at', 'updated_at', 'is_approved')
        }),
    )
    
    actions = ['approve_comments', 'reject_comments']
    
    def approve_comments(self, request, queryset):
        """Approve selected comments"""
        updated = queryset.update(is_approved=True)
        self.message_user(request, f'{updated} comment(s) approved.')
    approve_comments.short_description = 'Approve selected comments'
    
    def reject_comments(self, request, queryset):
        """Reject selected comments"""
        updated = queryset.update(is_approved=False)
        self.message_user(request, f'{updated} comment(s) rejected.')
    reject_comments.short_description = 'Reject selected comments'
