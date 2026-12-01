from django.conf import settings
from django.db import models
from django.utils import timezone

from dashboard.models import Blog, BLOG_STATUS_CHOICES


class BlogReviewAction(models.Model):
    """
    Store each admin review action for a blog.
    This allows tracking approvals and rejection reasons.
    """
    blog = models.ForeignKey(
        Blog,
        on_delete=models.CASCADE,
        related_name='review_actions'
    )
    reviewer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='blog_reviews'
    )
    status = models.CharField(
        max_length=20,
        choices=BLOG_STATUS_CHOICES,
        default='pending'
    )
    rejection_reason = models.TextField(blank=True)
    reviewed_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['-reviewed_at']
        verbose_name = 'Blog Review Action'
        verbose_name_plural = 'Blog Review Actions'

    def __str__(self):
        return f"{self.blog.title} reviewed as {self.status}"


class FeedbackMessage(models.Model):
    """
    Store visitor feedback messages.
    """
    name = models.CharField(max_length=120)
    email = models.EmailField()
    message = models.TextField()
    submitted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-submitted_at']
        verbose_name = 'Feedback Message'
        verbose_name_plural = 'Feedback Messages'

    def __str__(self):
        return f"Feedback from {self.name}"


class ContactMessage(models.Model):
    """
    Store contact form submissions from visitors.
    """
    name = models.CharField(max_length=120)
    email = models.EmailField()
    subject = models.CharField(max_length=200)
    message = models.TextField()
    submitted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-submitted_at']
        verbose_name = 'Contact Message'
        verbose_name_plural = 'Contact Messages'

    def __str__(self):
        return f"Contact message: {self.subject} by {self.name}"
