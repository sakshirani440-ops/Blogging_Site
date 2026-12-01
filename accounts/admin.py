from django.contrib import admin
from .models import BlogPost, BloggerProfile


@admin.register(BlogPost)
class BlogPostAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'published_date', 'approved')
    list_filter = ('approved', 'published_date')
    search_fields = ('title', 'author', 'summary')
    ordering = ('-published_date',)

admin.site.register(BloggerProfile)
