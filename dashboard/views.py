from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.db.models import Q, Count, Sum
from datetime import datetime
from .models import Blog, BlogLike, BlogComment, BLOG_STATUS_CHOICES
from .forms import BlogForm, BlogCommentForm
from .forms import UserUpdateForm, ProfileUpdateForm
from accounts.models import BloggerProfile
from reportlab.pdfgen import canvas
from django.http import HttpResponse
from datetime import datetime


@login_required(login_url='accounts:login')
def dashboard(request):
    """
    Main dashboard view showing overview statistics.
    Displays blog stats and quick actions.
    """
    user = request.user
    
    # Get statistics for the user
    total_blogs = Blog.objects.filter(author=user).count()
    approved_blogs = Blog.objects.filter(author=user, status='approved').count()
    pending_blogs = Blog.objects.filter(author=user, status='pending').count()
    rejected_blogs = Blog.objects.filter(author=user, status='rejected').count()
    
    # Calculate total views and likes
    total_views = Blog.objects.filter(author=user).aggregate(
        total=Sum('views')
    )['total'] or 0
    
    total_likes = BlogLike.objects.filter(
        blog__author=user
    ).count()
    
    context = {
        'total_blogs': total_blogs,
        'approved_blogs': approved_blogs,
        'pending_blogs': pending_blogs,
        'rejected_blogs': rejected_blogs,
        'total_views': total_views,
        'total_likes': total_likes,
    }
    
    return render(request, 'dashboard/dashboard_home.html', context)


@login_required(login_url='accounts:login')
def my_blogs(request):
    """
    Display all blogs of the logged-in user in a master-detail layout.
    Left panel: list of blogs
    Right panel: blog details when selected
    """
    user = request.user
    
    # Get all blogs for the user
    blogs = Blog.objects.filter(author=user).annotate(
        like_count=Count('likes'),
        comment_count=Count('comments')
    ).order_by('-created_at')
    
    # Get selected blog from URL parameter or default to first
    blog_id = request.GET.get('blog_id')
    selected_blog = None

    if blog_id:
        selected_blog = get_object_or_404(blogs, id=blog_id)
    else:
        selected_blog = blogs.first()
    
    selected_tags = []
    if selected_blog and selected_blog.tags:
        selected_tags = [tag.strip() for tag in selected_blog.tags.split(',') if tag.strip()]
    
    context = {
        'blogs': blogs,
        'selected_blog': selected_blog,
        'selected_tags': selected_tags,
    }
    
    return render(request, 'dashboard/my_blogs.html', context)


@login_required(login_url='accounts:login')
def blog_detail_ajax(request, blog_id):
    """
    API endpoint for fetching blog details via AJAX.
    Used for master-detail panel interaction.
    Returns JSON with blog data.
    """
    try:
        blog = Blog.objects.get(id=blog_id, author=request.user)
        blog.like_count = blog.likes.count()
        blog.comment_count = blog.comments.count()
        
        # Format date for display
        published_date = blog.published_at.strftime('%B %d, %Y') if blog.published_at else 'Not published'
        created_date = blog.created_at.strftime('%B %d, %Y')
        
        data = {
            'id': blog.id,
            'title': blog.title,
            'content': blog.content,
            'category': blog.category,
            'tags': blog.tags,
            'status': blog.get_status_display(),
            'created_at': created_date,
            'published_at': published_date,
            'views': blog.views,
            'likes': blog.like_count,
            'comments': blog.comment_count,
            'featured_image': blog.featured_image.url if blog.featured_image else '',
            'rejection_reason': blog.rejection_reason,
        }
        return JsonResponse(data)
    except Blog.DoesNotExist:
        return JsonResponse({'error': 'Blog not found'}, status=404)


@login_required(login_url='accounts:login')
def create_blog(request):
    """
    Handle blog creation.
    GET: Show empty blog form
    POST: Save new blog
    """
    if request.method == 'POST':
        form = BlogForm(request.POST, request.FILES)
        if form.is_valid():
            blog = form.save(commit=False)
            blog.author = request.user
            
            # Determine status based on button clicked
            if 'save_draft' in request.POST:
                blog.status = 'draft'
            else:
                blog.status = 'pending'
                blog.published_at = datetime.now()
            
            blog.save()
            
            if blog.status == 'draft':
                messages.success(request, 'Blog saved as draft successfully!')
            else:
                messages.success(request, 'Blog submitted for approval!')
            
            return redirect('dashboard:my_blogs')
        else:
            # Show form errors
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
    else:
        form = BlogForm()
    
    context = {'form': form, 'page_title': 'Create New Blog'}
    return render(request, 'dashboard/create_blog.html', context)

@login_required(login_url='accounts:login')
def blog_comments(request):
    # Show all comments for blogs authored by the logged-in user
    comments = (
        BlogComment.objects.select_related('blog')
        .filter(blog__author=request.user)
        .order_by('-created_at')
    )
    context = {
        'comments': comments,
    }
    return render(request, 'dashboard/blog_comments.html', context)



@login_required(login_url='accounts:login')
def edit_blog(request, blog_id):
    """
    Handle blog editing.
    GET: Show form pre-filled with blog data
    POST: Update blog
    """
    blog = get_object_or_404(Blog, id=blog_id, author=request.user)
    
    if request.method == 'POST':
        form = BlogForm(request.POST, request.FILES, instance=blog)
        if form.is_valid():
            blog = form.save(commit=False)
            
            # Keep original status unless user changes it
            if 'publish' in request.POST and blog.status == 'draft':
                blog.status = 'pending'
                blog.published_at = datetime.now()
                messages.info(request, 'Blog submitted for approval!')
            else:
                # blog.save()
                messages.success(request, 'Blog updated successfully!')
            
            blog.save()
            return redirect('dashboard:my_blogs')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
    else:
        form = BlogForm(instance=blog)
    
    context = {
        'form': form,
        'blog': blog,
        'page_title': f'Edit: {blog.title}',
        'is_edit': True
    }
    return render(request, 'dashboard/edit_blog.html', context)


@login_required(login_url='accounts:login')
def delete_blog(request, blog_id):
    """
    Delete a blog with confirmation.
    Only the blog author can delete their blog.
    """
    blog = get_object_or_404(Blog, id=blog_id, author=request.user)
    
    if request.method == 'POST':
        blog.delete()
        messages.success(request, 'Blog deleted successfully!')
        return redirect('dashboard:my_blogs')
    
    context = {'blog': blog}
    return render(request, 'dashboard/delete_confirmation.html', context)


@login_required(login_url='accounts:login')
def blog_status(request):
    """
    Show blog approval status for all user blogs.
    Displays pending, approved, and rejected blogs separately.
    """
    user = request.user
    
    # Group blogs by status
    pending_blogs = Blog.objects.filter(
        author=user,
        status='pending'
    ).annotate(
        like_count=Count('likes'),
        comment_count=Count('comments')
    )
    
    approved_blogs = Blog.objects.filter(
        author=user,
        status='approved'
    ).annotate(
        like_count=Count('likes'),
        comment_count=Count('comments')
    )
    
    rejected_blogs = Blog.objects.filter(
        author=user,
        status='rejected'
    ).annotate(
        like_count=Count('likes'),
        comment_count=Count('comments')
    )
    
    context = {
        'pending_blogs': pending_blogs,
        'approved_blogs': approved_blogs,
        'rejected_blogs': rejected_blogs,
    }
    
    return render(request, 'dashboard/blog_status.html', context)


@login_required(login_url='accounts:login')
def profile_view(request):
    """
    Display user profile with statistics.
    Shows user info, bio, social links, and blog statistics.
    """
    user = request.user
    
    # Get user statistics
    total_blogs = Blog.objects.filter(author=user).count()
    approved_blogs = Blog.objects.filter(author=user, status='approved').count()
    
    total_views = Blog.objects.filter(author=user).aggregate(
        total=Sum('views')
    )['total'] or 0
    
    total_likes = BlogLike.objects.filter(blog__author=user).count()
    
    # Get user profile from accounts app (if it exists)
    from accounts.models import BloggerProfile
    try:
        profile = BloggerProfile.objects.get(user=user)
    except BloggerProfile.DoesNotExist:
        profile = None
    
    context = {
        'profile': profile,
        'total_blogs': total_blogs,
        'approved_blogs': approved_blogs,
        'total_views': total_views,
        'total_likes': total_likes,
    }
    
    return render(request, 'dashboard/profile.html', context)


# Helper function to get status badge color
def get_status_badge_color(status):
    """
    Return Bootstrap badge color class based on blog status.
    
    Args:
        status (str): Blog status (draft, pending, approved, rejected)
    
    Returns:
        str: Bootstrap badge class
    """
    status_colors = {
        'draft': 'secondary',      # Gray
        'pending': 'warning',      # Yellow
        'approved': 'success',     # Green
        'rejected': 'danger',      # Red
    }
    return status_colors.get(status, 'secondary')

@login_required(login_url='accounts:login')
def edit_profile(request):

    profile, created = BloggerProfile.objects.get_or_create(
        user=request.user
    )

    if request.method == 'POST':

        user_form = UserUpdateForm(
            request.POST,
            instance=request.user
        )

        profile_form = ProfileUpdateForm(
            request.POST,
            request.FILES,
            instance=profile
        )

        if user_form.is_valid() and profile_form.is_valid():

            user_form.save()
            profile_form.save()

            messages.success(
                request,
                'Profile updated successfully!'
            )

            return redirect('dashboard:profile')

    else:

        user_form = UserUpdateForm(
            instance=request.user
        )

        profile_form = ProfileUpdateForm(
            instance=profile
        )

    context = {
        'user_form': user_form,
        'profile_form': profile_form,
        'profile': profile
    }

    return render(request,'dashboard/edit_profile.html',context)

@login_required(login_url='accounts:login')
def download_profile_pdf(request):
    user = request.user
    blogs = Blog.objects.filter(author=user)
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="profile.pdf"'

    p = canvas.Canvas(response)

    p.setFont("Helvetica-Bold", 20)

    p.drawString(
        50,
        800,
        "Profile Report"
    )

    p.line(
        50,
        790,
        500,
        790
    )

    p.setFont("Helvetica", 14)

    p.drawString(
        50,
        750,
        "Username"
    )

    p.setFont("Helvetica", 14)

    p.drawString(
        170,
        750,
        ":" + user.username
    )

    p.setFont("Helvetica", 14)

    p.drawString(
        50,
        730,
        "First Name"
    )

    p.setFont("Helvetica", 14)

    p.drawString(
        170,
        730,
        ":" + user.first_name
    )

    p.setFont("Helvetica", 14)

    p.drawString(
        50,
        710,
        "Last Name"
    )

    p.setFont("Helvetica", 14)

    p.drawString(
        170,
        710,
        ":" + user.last_name
    )

    p.setFont("Helvetica-Bold", 16)
    p.line(
        50,
        660,
        220,
        660
    )

    p.drawString(
        50,
        670,
        "Blog Statistics"
    )

    p.setFont("Helvetica", 14)

    p.drawString(
        50,
        620,
        "Total Blogs"
    )

    p.setFont("Helvetica", 14)

    p.drawString(
        170,
        620,
        ":" + str(blogs.count())
    )

    p.setFont("Helvetica", 14)

    p.drawString(
        50,
        600,
        "Approved Blogs"
    )

    p.setFont("Helvetica", 14)

    p.drawString(
        170,
        600,
        ":" + str(blogs.filter(status='approved').count())
    )

    p.setFont("Helvetica", 14)

    p.drawString(
        50,
        580,
        "Pending Blogs"
    )

    p.setFont("Helvetica", 14)

    p.drawString(
        170,
        580,
        ":" + str(blogs.filter(status='pending').count())
    )

    p.setFont("Helvetica", 14)

    p.drawString(
        50,
        560,
        "Rejected Blogs"
    )

    p.setFont("Helvetica", 14)

    p.drawString(
        170,
        560,
        ":" + str(blogs.filter(status='rejected').count())
    )

    p.setFont("Helvetica-Bold", 16)
    p.line(
        50,
        510,
        180,
        510
    )
    p.drawString(
        50,
        520,
        "Blogs Details:"
    )

    y = 470
    for blog in blogs:
        
        p.setFont("Helvetica", 14)

        p.drawString(
            50,
            y,
            f"Blog Title: {blog.title} | Status: {blog.get_status_display()} | Views: {blog.views} | Likes: {blog.likes.count()} | Comments: {blog.comments.count()}"
        )
        y -= 20

    p.save()
    return response

def get_client_ip(request):
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip

@require_POST
def like_blog(request, slug):
    blog = get_object_or_404(Blog, slug=slug, status='approved')
    ip = get_client_ip(request)
    liked, created = BlogLike.objects.get_or_create(blog=blog, ip_address=ip)
    likes_count = blog.likes.count()

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        status = 'liked' if created else 'already_liked'
        return JsonResponse({'status': status, 'likes_count': likes_count})

    next_url = request.POST.get('next') or request.META.get('HTTP_REFERER') or '/'
    if created:
        messages.success(request, 'Thanks for liking this blog!')
    else:
        messages.info(request, 'You already liked this blog.')
    return redirect(next_url)