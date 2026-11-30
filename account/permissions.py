from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied

ADMIN_GROUP_NAMES = {'admin', 'administrator'}
KASIR_GROUP_NAMES = {'staff', 'kasir', 'kaixa'}
ARMAZEN_GROUP_NAMES = {'armazen', 'logistik', 'gudang'}


def get_user_group_names_lower(user):
    if not user.is_authenticated or not user.is_active:
        return set()
    return {name.lower() for name in user.groups.values_list('name', flat=True)}


def is_admin(user):
    if not user.is_authenticated or not user.is_active:
        return False
    if user.is_superuser:
        return True
    return bool(get_user_group_names_lower(user).intersection(ADMIN_GROUP_NAMES))


def is_kasir(user):
    groups = get_user_group_names_lower(user)
    return bool(groups.intersection(KASIR_GROUP_NAMES))


def is_armazen(user):
    groups = get_user_group_names_lower(user)
    return bool(groups.intersection(ARMAZEN_GROUP_NAMES))


def admin_required(view_func):
    @wraps(view_func)
    @login_required(login_url='login')
    def wrapper(request, *args, **kwargs):
        if not is_admin(request.user):
            raise PermissionDenied
        return view_func(request, *args, **kwargs)

    return wrapper


def role_required(*allowed_roles):
    normalized = {r.lower() for r in allowed_roles}

    def decorator(view_func):
        @wraps(view_func)
        @login_required(login_url='login')
        def wrapper(request, *args, **kwargs):
            if request.user.is_superuser:
                return view_func(request, *args, **kwargs)
            user_groups = get_user_group_names_lower(request.user)
            if not user_groups.intersection(normalized):
                raise PermissionDenied
            return view_func(request, *args, **kwargs)

        return wrapper

    return decorator


# ============================================================
# KONSTANTA ROLE UNTUK FORMS.PY & VIEW MANAGEMENT
# ============================================================
ROLE_NAMES = (
    'Admin',
    'Armazen',
    'Kasir',
)

ROLE_CHOICES = [
    (role, role) for role in ROLE_NAMES
]