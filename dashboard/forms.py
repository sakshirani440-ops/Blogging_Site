from django import forms
from django.utils.text import slugify
from .models import Blog, BlogComment
from django.contrib.auth.models import User
from accounts.models import BloggerProfile

class BlogForm(forms.ModelForm):
    """
    Form for creating and editing blog posts.
    Includes validation and helpful form widgets.
    """
    # Custom field to help users understand slug
    slug_help = forms.CharField(
        required=False,
        widget=forms.HiddenInput(),
        help_text="Auto-generated from title"
    )
    
    class Meta:
        model = Blog
        fields = ['title', 'content', 'featured_image', 'category', 'tags']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your blog title',
                'maxlength': '250'
            }),
            'content': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Write your blog content here...',
                'rows': 12,
                'id': 'blog-content-editor'
            }),
            'featured_image': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*'
            }),
            'category': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., Technology, Lifestyle, Business',
                'maxlength': '100'
            }),
            'tags': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., python, web, django (comma-separated)',
                'maxlength': '500'
            }),
        }
        labels = {
            'title': 'Blog Title *',
            'content': 'Blog Content *',
            'featured_image': 'Cover Image',
            'category': 'Category',
            'tags': 'Tags',
        }
    
    def clean_title(self):
        """Validate and clean the title field"""
        title = self.cleaned_data.get('title')
        if not title or len(title.strip()) < 5:
            raise forms.ValidationError("Blog title must be at least 5 characters.")
        return title.strip()
    
    def clean_content(self):
        """Validate and clean the content field"""
        content = self.cleaned_data.get('content')
        if not content or len(content.strip()) < 20:
            raise forms.ValidationError("Blog content must be at least 20 characters.")
        return content.strip()
    
    def save(self, commit=True):
        """Save the blog and auto-generate slug if new"""
        blog = super().save(commit=False)
        
        # Auto-generate slug from title if not provided
        if not blog.slug:
            blog.slug = slugify(blog.title)
        
        if commit:
            blog.save()
        return blog


class BlogCommentForm(forms.ModelForm):
    """
    Form for creating blog comments and replies.
    Simple and beginner-friendly.
    """
    class Meta:
        model = BlogComment
        fields = [
            'name',
            'email',
            'content'
            ]
        widgets = {
            'name': forms.TextInput(
                attrs={
                    'class':'form-control',
                    'placeholder':'Your name *'
                }
            ),
            'email': forms.EmailInput(
                attrs={
                    'class':'form-control',
                    'placeholder':'Your email *'
                }
            ),
            'content': forms.Textarea(
                attrs={
                    'class':'form-control',
                    'placeholder':'Your comment *',
                    'rows': 3
                }
            )
        }
        labels = {
            'content': 'Your Comment *',
        }
    
    def clean_content(self):
        """Ensure comment is not empty"""
        content = self.cleaned_data.get('content')
        if not content or len(content.strip()) < 3:
            raise forms.ValidationError("Comment must be at least 3 characters.")
        return content.strip()

class UserUpdateForm(forms.ModelForm):
    class Meta:
        model = User
        fields = [
            'first_name',
            'last_name',
            'email',
        ]
        widgets = {
            'first_name': forms.TextInput(
                attrs={
                    'class':'form-control'
                    }
            ),
            'last_name': forms.TextInput(
                attrs={
                    'class':'form-control'
                }
            ),
            'email': forms.EmailInput(
                attrs={
                    'class':'form-control'
                }
            ),
        }

class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = BloggerProfile
        fields = [
            'profile_image',
            'bio',
        ]
        widgets = {
            'profile_image': forms.FileInput(
                attrs={
                    'class':'form-control',
                    'accept':'image/*'
                }
            ),
            'bio': forms.Textarea(
                attrs={
                    'class':'form-control',
                    'placeholder':'Write a short bio about yourself...',
                    'rows':5
                }
            )
        }