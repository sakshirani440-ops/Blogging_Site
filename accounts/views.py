from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.db.models import F, Q
from .models import BloggerProfile
from .forms import BloggerRegistrationForm
from django.contrib.auth.forms import AuthenticationForm, PasswordChangeForm
from django.contrib.auth import login, authenticate, update_session_auth_hash
from django.contrib import messages
from django.contrib.auth.views import PasswordResetView 
from django.urls import reverse_lazy
from django.contrib.auth.decorators import login_required
from .forms import ContactForm, FeedbackForm
from dashboard.models import Blog
from dashboard.forms import BlogCommentForm

def home(request):
    blogs = Blog.objects.filter(status='approved').order_by('-created_at')[:20]
    trending_blogs = Blog.objects.filter(status='approved').order_by('-views')[:10]
    featured_blog = Blog.objects.filter(status='approved').order_by('-views').first()
    return render(request, 'home.html', {'blogs':blogs,'trending_blogs':trending_blogs,'featured_blog':featured_blog})


def blogs(request):
    search = request.GET.get('search', '').strip()
    blogs = Blog.objects.filter(status='approved').order_by('-created_at')
    if search:
        blogs = blogs.filter(
            Q(category__icontains=search) |
            Q(title__icontains=search) |
            Q(content__icontains=search)
        )

    context = {'blogs': blogs, 'search': search}
    return render(request, 'blogs.html', context)


def blog_detail(request, slug):
    blog = get_object_or_404(Blog, slug=slug, status='approved')
    Blog.objects.filter(pk=blog.pk).update(views=F('views') + 1)
    blog.refresh_from_db()
    tags = [tag.strip() for tag in blog.tags.split(',') if tag.strip()] if blog.tags else []

    comment_form = BlogCommentForm()
    approved_comments = blog.comments.filter(is_approved=True).order_by('created_at')
    if request.method == 'POST':
        comment_form = BlogCommentForm(request.POST)
        if comment_form.is_valid():
            comment = comment_form.save(commit=False)
            comment.blog = blog
            comment.save()
            messages.success(request, 'Your comment was submitted and will be visible soon!')
            return redirect('accounts:blog_detail', slug=blog.slug)

    return render(request, 'blog_detail.html', {
        'blog': blog,
        'tags': tags,
        'comment_form': comment_form,
        'approved_comments': approved_comments,
    })
    


def contact(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your message has been sent successfully!')
            return redirect('accounts:contact')
    else:
        form = ContactForm()
    return render(request, 'contact.html', {'form': form})


def feedback(request):
    if request.method == 'POST':
        form = FeedbackForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your feedback has been submitted successfully!')
            return redirect('accounts:feedback')
    else:
        form = FeedbackForm()
    return render(request, 'feedback.html', {'form': form})


def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            
            # Admin users
            if user.is_staff:
                return redirect('adminpanel:dashboard')

            # Regular bloggers
            return redirect('dashboard:dashboard_home')

        # Try email-based login fallback so the user can sign in with email or username.
        username_or_email = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        if username_or_email and password and '@' in username_or_email:
            users = User.objects.filter(email__iexact=username_or_email)

            for user_obj in users:
                authenticated_user = authenticate(request, username=user_obj.username, password=password)

                if authenticated_user is not None:
                    login(request, authenticated_user)

                    if authenticated_user.is_staff:
                        return redirect('adminpanel:dashboard')
                    
                    return redirect('dashboard:dashboard_home')
    else:
        form = AuthenticationForm()
    return render(request, 'login.html', {'form': form})


def register_view(request):
    if request.method == 'POST':
        form = BloggerRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            BloggerProfile.objects.create(user=user)
            messages.success(request, 'Registration successful. You can now log in from the home page.')
        else:
            print(form.errors)
            messages.error(request, form.errors)

    return redirect('accounts:home')

class CustomPasswordResetView(PasswordResetView):
    template_name = 'password_reset.html'
    email_template_name = 'password_reset_email.txt'
    html_email_template_name = 'password_reset_email.html'
    success_url = reverse_lazy('accounts:home')

    def form_valid(self, form):

        messages.success(self.request, 'Password reset link has been sent successfully to your email.')

        return super().form_valid(form)


@login_required(login_url='accounts:login')
def password_change_view(request):
    """
    View for changing user password.
    GET: Show the password change form
    POST: Update the password
    """
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            # Keep the user logged in after password change
            update_session_auth_hash(request, user)
            messages.success(request, 'Your password has been changed successfully!')
            return redirect('accounts:password_change_done')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, error)
    else:
        form = PasswordChangeForm(request.user)
    
    context = {
        'form': form,
    }
    return render(request, 'password_change.html', context)


@login_required(login_url='accounts:login')
def password_change_done_view(request):
    """
    View shown after password is successfully changed.
    """
    return render(request, 'password_change_done.html')
