from django.urls import path, reverse_lazy
from django.contrib.auth import views as auth_views
from .views import CustomPasswordResetView, password_change_view, password_change_done_view
from . import views

app_name = 'accounts'

urlpatterns = [
    path('', views.home, name='home'),
    path('blogs/', views.blogs, name='blogs'),
    path('blogs/<slug:slug>/', views.blog_detail, name='blog_detail'),
    path('contact/', views.contact, name='contact'),
    path('feedback/', views.feedback, name='feedback'),
    path('login/', views.login_view, name='login'),
    path('register/',views.register_view, name='register'),
    path('logout/', auth_views.LogoutView.as_view(next_page=reverse_lazy('accounts:home')), name='logout'),
    path('password-change/', password_change_view, name='password_change'),
    path('password-change/done/', password_change_done_view, name='password_change_done'),
    path('password-reset/', CustomPasswordResetView.as_view(), name='password_reset'),
    path('password-reset/done/', auth_views.PasswordResetDoneView.as_view(template_name='password_reset_done.html'), name='password_reset_done'),
    path('reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(template_name='password_reset_confirm.html',success_url=reverse_lazy('accounts:password_reset_complete')), name='password_reset_confirm'),
    path('reset/done/', auth_views.PasswordResetCompleteView.as_view(template_name='password_reset_complete.html'), name='password_reset_complete'),
] 
