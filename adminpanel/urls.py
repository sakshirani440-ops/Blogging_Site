from django.urls import path
from . import views

app_name = 'adminpanel'

urlpatterns = [
    path('', views.dashboard_home, name='dashboard'),
    path('blogs/', views.all_blogs, name='all_blogs'),
    path('blogs/pending/', views.pending_blogs, name='pending_blogs'),
    path('blogs/approved/', views.approved_blogs, name='approved_blogs'),
    path('blogs/rejected/', views.rejected_blogs, name='rejected_blogs'),
    path('blogs/<int:blog_id>/', views.blog_review, name='blog_review'),
    path('blogs/<int:blog_id>/approve/', views.approve_blog, name='approve_blog'),
    path('blogs/<int:blog_id>/reject/', views.reject_blog, name='reject_blog'),
    path('comments/', views.comments, name='comments'),
    path('comments/<int:comment_id>/approve/', views.approve_comment, name='approve_comment'),
    path('comments/<int:comment_id>/delete/', views.delete_comment, name='delete_comment'),
    path('feedback/', views.feedback_list, name='feedback_list'),
    path('feedback/<int:feedback_id>/', views.feedback_detail, name='feedback_detail'),
    path('feedback/<int:feedback_id>/delete/', views.delete_feedback, name='delete_feedback'),
    path('contacts/', views.contact_messages, name='contact_messages'),
    path('contacts/<int:message_id>/', views.contact_message_detail, name='contact_message_detail'),
    path('contacts/<int:message_id>/delete/', views.delete_contact_message, name='delete_contact_message'),
    path('profile/', views.profile, name='profile'),
]
