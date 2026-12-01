from django.contrib import messages
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.decorators import user_passes_test
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth.models import User
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from dashboard.models import Blog, BlogComment
from .forms import AdminPasswordChangeForm, AdminProfileForm, BlogRejectForm, SearchForm
from .models import BlogReviewAction, ContactMessage, FeedbackMessage


def admin_required(view_func):
    """Decorator that allows only staff users to access the admin panel."""
    return user_passes_test(
        lambda user: user.is_active and user.is_staff,
        login_url='accounts:login'
    )(view_func)


def paginate_queryset(request, queryset, per_page=12):
    """Paginate a queryset in a reusable way."""
    paginator = Paginator(queryset, per_page)
    page_number = request.GET.get('page')
    return paginator.get_page(page_number)


def get_search_queryset(request, base_queryset, fields):
    """Filter a queryset using a list of model fields for a search term."""
    query = request.GET.get('q', '').strip()
    if query and fields:
        search_filter = Q()
        for field in fields:
            search_filter |= Q(**{f"{field}__icontains": query})
        return base_queryset.filter(search_filter), query
    return base_queryset, query


@admin_required
def dashboard_home(request):
    """Show admin dashboard statistics."""
    total_blogs = Blog.objects.count()
    pending_blogs = Blog.objects.filter(status='pending').count()
    approved_blogs = Blog.objects.filter(status='approved').count()
    rejected_blogs = Blog.objects.filter(status='rejected').count()
    total_users = User.objects.count()
    total_feedback = FeedbackMessage.objects.count()
    total_contacts = ContactMessage.objects.count()
    pending_comments = BlogComment.objects.filter(is_approved=False).count()

    context = {
        'total_blogs': total_blogs,
        'pending_blogs': pending_blogs,
        'approved_blogs': approved_blogs,
        'rejected_blogs': rejected_blogs,
        'total_users': total_users,
        'total_feedback': total_feedback,
        'total_contacts': total_contacts,
        'pending_comments': pending_comments,
    }
    return render(request, 'adminpanel/dashboard.html', context)


@admin_required
def all_blogs(request):
    """List all blogs for admin review and management."""
    queryset = Blog.objects.select_related('author').all()
    queryset, query = get_search_queryset(request, queryset, ['title', 'author__username', 'category', 'tags'])
    blogs = paginate_queryset(request, queryset.order_by('-created_at'))
    return render(request, 'adminpanel/all_blogs.html', {
        'blogs': blogs,
        'query': query,
        'page_title': 'All Blogs',
    })


@admin_required
def pending_blogs(request):
    """Show pending blogs that still need admin review."""
    queryset = Blog.objects.select_related('author').filter(status='pending')
    queryset, query = get_search_queryset(request, queryset, ['title', 'author__username', 'category', 'tags'])
    blogs = paginate_queryset(request, queryset)
    return render(request, 'adminpanel/pending_blogs.html', {
        'blogs': blogs,
        'query': query,
    })


@admin_required
def approved_blogs(request):
    """Show blogs that have already been approved."""
    queryset = Blog.objects.select_related('author').filter(status='approved')
    queryset, query = get_search_queryset(request, queryset, ['title', 'author__username', 'category', 'tags'])
    blogs = paginate_queryset(request, queryset)
    return render(request, 'adminpanel/approved_blogs.html', {
        'blogs': blogs,
        'query': query,
    })


@admin_required
def rejected_blogs(request):
    """Show rejected blogs and reasons for rejection."""
    queryset = Blog.objects.select_related('author').filter(status='rejected')
    queryset, query = get_search_queryset(request, queryset, ['title', 'author__username', 'category', 'tags'])
    blogs = paginate_queryset(request, queryset)
    return render(request, 'adminpanel/rejected_blogs.html', {
        'blogs': blogs,
        'query': query,
    })


@admin_required
def blog_review(request, blog_id):
    """Display a single blog with approve and reject controls."""
    blog = get_object_or_404(Blog, id=blog_id)
    reject_form = BlogRejectForm()
    return render(request, 'adminpanel/blog_review.html', {
        'blog': blog,
        'reject_form': reject_form,
    })


@admin_required
def comments(request):
    """Show comments waiting for moderation."""
    pending_comments = BlogComment.objects.select_related('blog').filter(is_approved=False).order_by('-created_at')
    approved_comments = BlogComment.objects.select_related('blog').filter(is_approved=True).order_by('-created_at')
    return render(request, 'adminpanel/comments.html', {
        'pending_comments': pending_comments,
        'approved_comments': approved_comments,
    })


@admin_required
def approve_comment(request, comment_id):
    """Approve a comment so it appears on the public blog detail page."""
    comment = get_object_or_404(BlogComment, id=comment_id)
    if request.method == 'POST':
        comment.is_approved = True
        comment.save()
        messages.success(request, 'Comment approved successfully.')
    return redirect('adminpanel:comments')


@admin_required
def delete_comment(request, comment_id):
    """Delete a comment permanently."""
    comment = get_object_or_404(BlogComment, id=comment_id)
    if request.method == 'POST':
        comment.delete()
        messages.success(request, 'Comment deleted successfully.')
    return redirect('adminpanel:comments')


@admin_required
def approve_blog(request, blog_id):
    """Approve a blog and make it publicly visible."""
    blog = get_object_or_404(Blog, id=blog_id)
    blog.status = 'approved'
    blog.rejection_reason = ''
    if not blog.published_at:
        blog.published_at = timezone.now()
    blog.save()
    BlogReviewAction.objects.create(
        blog=blog,
        reviewer=request.user,
        status='approved'
    )
    messages.success(request, 'Blog approved successfully. It is now visible on the public website.')
    return redirect('adminpanel:pending_blogs')


@admin_required
def reject_blog(request, blog_id):
    """Reject a blog and store the rejection reason."""
    blog = get_object_or_404(Blog, id=blog_id)
    if request.method == 'POST':
        form = BlogRejectForm(request.POST)
        if form.is_valid():
            blog.status = 'rejected'
            blog.rejection_reason = form.cleaned_data['rejection_reason']
            blog.save()
            BlogReviewAction.objects.create(
                blog=blog,
                reviewer=request.user,
                status='rejected',
                rejection_reason=blog.rejection_reason
            )
            messages.success(request, 'Blog rejected successfully and the reason was saved.')
            return redirect('adminpanel:pending_blogs')
        messages.error(request, 'Please enter a reason before rejecting the blog.')
    return redirect('adminpanel:blog_review', blog_id=blog_id)


@admin_required
def feedback_list(request):
    """Show feedback sent by website visitors."""
    queryset = FeedbackMessage.objects.all()
    queryset, query = get_search_queryset(request, queryset, ['name', 'email', 'message'])
    feedback = paginate_queryset(request, queryset)
    return render(request, 'adminpanel/feedback_list.html', {
        'feedback': feedback,
        'query': query,
    })


@admin_required
def feedback_detail(request, feedback_id):
    """Show the full feedback message."""
    feedback = get_object_or_404(FeedbackMessage, id=feedback_id)
    return render(request, 'adminpanel/feedback_detail.html', {'feedback': feedback})


@admin_required
def delete_feedback(request, feedback_id):
    """Delete a feedback message permanently."""
    feedback = get_object_or_404(FeedbackMessage, id=feedback_id)
    feedback.delete()
    messages.success(request, 'Feedback message deleted successfully.')
    return redirect('adminpanel:feedback_list')


@admin_required
def contact_messages(request):
    """Show contact form submissions."""
    queryset = ContactMessage.objects.all()
    queryset, query = get_search_queryset(request, queryset, ['name', 'email', 'subject', 'message'])
    messages_list = paginate_queryset(request, queryset)
    return render(request, 'adminpanel/contact_messages.html', {
        'messages_list': messages_list,
        'query': query,
    })


@admin_required
def contact_message_detail(request, message_id):
    """Show the full contact message in a modal-friendly view."""
    message = get_object_or_404(ContactMessage, id=message_id)
    return render(request, 'adminpanel/contact_detail.html', {'message': message})


@admin_required
def delete_contact_message(request, message_id):
    """Delete a contact message permanently."""
    message = get_object_or_404(ContactMessage, id=message_id)
    message.delete()
    messages.success(request, 'Contact message deleted successfully.')
    return redirect('adminpanel:contact_messages')


@admin_required
def profile(request):
    """Show admin profile details and allow updating profile and password."""
    user = request.user
    profile_form = AdminProfileForm(request.POST or None, instance=user)
    password_form = AdminPasswordChangeForm(user, request.POST or None)

    if request.method == 'POST':
        if 'update_profile' in request.POST and profile_form.is_valid():
            profile_form.save()
            messages.success(request, 'Profile information updated successfully.')
            return redirect('adminpanel:profile')
        elif 'change_password' in request.POST and password_form.is_valid():
            user = password_form.save()
            update_session_auth_hash(request, user)
            messages.success(request, 'Your password was updated successfully.')
            return redirect('adminpanel:profile')

    return render(request, 'adminpanel/profile.html', {
        'profile_form': profile_form,
        'password_form': password_form,
    })
