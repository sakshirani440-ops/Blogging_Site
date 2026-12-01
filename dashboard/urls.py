from django.urls import path
from . import views

# App name for URL reversal in templates
app_name = 'dashboard'

urlpatterns = [
    # Main dashboard
    path('', views.dashboard, name='dashboard_home'),
    
    # Blog management
    path('blogs/', views.my_blogs, name='my_blogs'),
    path('blogs/create/', views.create_blog, name='create_blog'),
    path('comments/',views.blog_comments,name='blog_comments'),
    path('blogs/<int:blog_id>/edit/', views.edit_blog, name='edit_blog'),
    path('blogs/<int:blog_id>/delete/', views.delete_blog, name='delete_blog'),
    path('blogs/<int:blog_id>/detail/', views.blog_detail_ajax, name='blog_detail_ajax'),
    
    # Blog status
    path('status/', views.blog_status, name='blog_status'),
    path('blogs/<slug:slug>/like/',views.like_blog,name='like_blog'),
    
    # User profile
    path('profile/', views.profile_view, name='profile'),
    path('profile/edit/', views.edit_profile, name='edit_profile'),
    path('download-profile-pdf/', views.download_profile_pdf, name='download_profile_pdf')
]
