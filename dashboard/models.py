from django.db import models
from django.contrib.auth.models import User
from django.utils.text import slugify


# Status choices for blogs
BLOG_STATUS_CHOICES = [
    ('draft', 'Draft'),
    ('pending', 'Pending'),
    ('approved', 'Approved'),
    ('rejected', 'Rejected'),
]


class Blog(models.Model):
    """
    Blog model to store blog posts created by users.
    """
    title = models.CharField(
        max_length=250,
        help_text='Enter a descriptive blog title'
    )
    slug = models.SlugField(
        unique=True,
        help_text='URL-friendly version of the title (auto-generated)'
    )
    content = models.TextField(
        help_text='Write your blog content here'
    )
    featured_image = models.ImageField(
        upload_to='blog_images/',
        blank=True,
        null=True,
        help_text='Upload a cover image for your blog'
    )
    category = models.CharField(
        max_length=100,
        default='General',
        help_text='Blog category (e.g., Technology, Lifestyle, etc.)'
    )
    tags = models.CharField(
        max_length=500,
        blank=True,
        help_text='Comma-separated tags (e.g., python, web, django)'
    )
    status = models.CharField(
        max_length=20,
        choices=BLOG_STATUS_CHOICES,
        default='draft',
        help_text='Current approval status of the blog'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    published_at = models.DateTimeField(blank=True, null=True)
    views = models.IntegerField(default=0)
    rejection_reason = models.TextField(
        blank=True,
        help_text="Admin's reason for rejecting the blog (if rejected)"
    )
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='blogs'
    )

    class Meta:
        verbose_name_plural = 'Blogs'
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):

        base_slug = slugify(self.title)
        slug = base_slug
        counter = 1

        while Blog.objects.filter(slug=slug).exclude(pk=self.pk).exists():
            slug = f"{base_slug}-{counter}"
            counter += 1

        self.slug = slug

        super().save(*args, **kwargs)
    
    def like_count(self):
        """Return the number of likes for this blog"""
        return self.likes.count()

    def comment_count(self):
        """Return the number of approved comments for this blog."""
        return self.comments.filter(is_approved=True).count()
    


class BlogComment(models.Model):

    blog = models.ForeignKey(
        Blog,
        on_delete=models.CASCADE,
        related_name='comments'
    )

    name = models.CharField(
        max_length=100
    )

    email = models.EmailField()

    content = models.TextField()

    parent = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='replies'
    )

    is_approved = models.BooleanField(
        default=False
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return f"{self.name} - {self.blog.title}"

class BlogLike(models.Model):
    blog = models.ForeignKey(
        Blog,
        on_delete=models.CASCADE,
        related_name='likes'
    )

    ip_address = models.GenericIPAddressField()

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        unique_together = (
            'blog',
            'ip_address'
        )

    def __str__(self):
        return f"{self.ip_address} liked {self.blog.title}"