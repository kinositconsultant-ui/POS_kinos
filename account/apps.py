from django.apps import AppConfig


class AccountConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'account'  # sesuaikan dengan nama app di INSTALLED_APPS

    def ready(self):
        import account.signals  # wajib agar login/logout & auto-profile aktif