from django.conf import settings
from django.contrib.auth.signals import user_logged_in, user_logged_out
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import LoginActivity


def _get_client_ip(request):
    if not request:
        return None
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        return x_forwarded_for.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR')


@receiver(user_logged_in)
def record_login(sender, request, user, **kwargs):
    LoginActivity.objects.create(
        user=user,
        action='login',
        ip_address=_get_client_ip(request),
        user_agent=request.META.get('HTTP_USER_AGENT', '') if request else '',
    )


@receiver(user_logged_out)
def record_logout(sender, request, user, **kwargs):
    if not user or not getattr(user, 'is_authenticated', False):
        return
    LoginActivity.objects.create(
        user=user,
        action='logout',
        ip_address=_get_client_ip(request),
        user_agent=request.META.get('HTTP_USER_AGENT', '') if request else '',
    )