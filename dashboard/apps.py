from django.apps import AppConfig

class DashboardConfig(AppConfig):
    """
    Configuration for the Dashboard app.
    This app handles the blogger dashboard UI and blog management.
    """
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'dashboard'
    verbose_name = 'Blogger Dashboard'
