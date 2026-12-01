from django.contrib import admin

from .models import BlogReviewAction, FeedbackMessage, ContactMessage


@admin.register(BlogReviewAction)
class BlogReviewActionAdmin(admin.ModelAdmin):
    list_display = ['blog', 'reviewer', 'status', 'reviewed_at']
    search_fields = ['blog__title', 'reviewer__username', 'status']
    list_filter = ['status', 'reviewed_at']


@admin.register(FeedbackMessage)
class FeedbackMessageAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'submitted_at']
    search_fields = ['name', 'email', 'message']
    readonly_fields = ['submitted_at']


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'subject', 'submitted_at']
    search_fields = ['name', 'email', 'subject', 'message']
    readonly_fields = ['submitted_at']
