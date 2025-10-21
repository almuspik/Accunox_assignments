from django.apps import AppConfig

class DjangoSignalsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'django_signals'

    def ready(self):
        # Import your actual signal handlers here, NOT test_signals
        import django_signals.signals  # if you have real signal handlers
