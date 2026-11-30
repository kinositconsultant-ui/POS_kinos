from django.conf import settings
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import Group, Permission, User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.db import IntegrityError, transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .models import LoginActivity, UserActivityLog
from .permissions import ADMIN_GROUP_NAMES, admin_required

LOGIN_URL_NAME = "account:login"
HOME_URL_NAME = "home"
USER_LIST_URL_NAME = "account:user_list"
ROLE_LIST_URL_NAME = "account:role_list"


def _get_safe_redirect_url(request, next_url):
    if not next_url:
        return None
    if url_has_allowed_host_and_scheme(
        url=next_url,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return next_url
    return None


def _is_protected_admin_group(group):
    return group.name.strip().lower() in ADMIN_GROUP_NAMES


def _is_last_admin_user(user_obj):
    if not user_obj.is_active:
        return False
    admin_users = (
        User.objects.filter(is_active=True)
        .filter(
            Q(is_superuser=True)
            | Q(groups__name__in=[name.capitalize() for name in ADMIN_GROUP_NAMES])
            | Q(groups__name__in=[name.upper() for name in ADMIN_GROUP_NAMES])
            | Q(groups__name__in=ADMIN_GROUP_NAMES)
        )
        .distinct()
    )
    return admin_users.count() == 1 and admin_users.filter(pk=user_obj.pk).exists()


def record_audit_log(actor, action, target_username, details=""):
    UserActivityLog.objects.create(
        actor=actor if getattr(actor, "is_authenticated", False) else None,
        target_username=str(target_username)[:150],
        action=str(action)[:50],
        details=str(details)[:1000],
    )


# ============================================================
# 1. LOGIN & LOGOUT
# ============================================================

def login_view(request):
    if request.user.is_authenticated:
        return redirect(HOME_URL_NAME)

    next_raw = request.POST.get("next") or request.GET.get("next") or ""

    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")

        if not username or not password:
            messages.error(request, "Favor hatama username no password.")
            return render(request, "login.html", {"next": next_raw})

        user = authenticate(request, username=username, password=password)
        if user is not None:
            if not user.is_active:
                messages.error(request, "Konta ida ne'e la ativu. Kontaktu administradór.")
                return render(request, "login.html", {"next": next_raw})

            login(request, user)
            safe_next = _get_safe_redirect_url(request, next_raw)
            if safe_next:
                return redirect(safe_next)
            return redirect(HOME_URL_NAME)

        messages.error(request, "Username ka password sala. Favor koko fali.")

    return render(request, "login.html", {"next": next_raw})


@login_required(login_url=LOGIN_URL_NAME)
@require_POST
def logout_view(request):
    logout(request)
    messages.success(request, "Ita sai ona husi sistema.")
    return redirect(LOGIN_URL_NAME)


# ============================================================
# 2. MANAJEMEN USER
# ============================================================

@admin_required
def user_list_view(request):
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        email = request.POST.get("email", "").strip().lower()
        password = request.POST.get("password", "")
        role_id = request.POST.get("role_id", "").strip()
        is_staff = "is_staff" in request.POST

        if not username or not password or not role_id:
            messages.error(request, "Favor prenxe username, password no role.")
            return redirect(USER_LIST_URL_NAME)

        if User.objects.filter(username__iexact=username).exists():
            messages.error(request, f'Username "{username}" iha ona. Favor hili naran seluk.')
            return redirect(USER_LIST_URL_NAME)

        try:
            validate_password(password)
            role = get_object_or_404(Group, id=role_id)

            with transaction.atomic():
                new_user = User.objects.create_user(
                    username=username,
                    email=email,
                    password=password,
                    is_staff=is_staff,
                )
                new_user.groups.add(role)
                record_audit_log(
                    actor=request.user,
                    action="CREATE_USER",
                    target_username=new_user.username,
                    details=f'Konta foun kria ho role "{role.name}".',
                )

            messages.success(request, "Konta utilizador foun kria ho susesu.")
        except ValidationError as erro:
            for mensajen in erro.messages:
                messages.error(request, mensajen)
        except IntegrityError:
            messages.error(request, "Konta la konsege kria. Favor verifika dadus no koko fali.")

        return redirect(USER_LIST_URL_NAME)

    users = User.objects.all().prefetch_related("groups").order_by("username")
    roles = Group.objects.all().order_by("name")
    return render(request, "user/user_list.html", {"users": users, "roles": roles})


@admin_required
def user_create_view(request):
    roles = Group.objects.all().order_by("name")

    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        email = request.POST.get("email", "").strip().lower()
        password = request.POST.get("password", "")
        role_id = request.POST.get("role_id", "").strip()
        is_staff = "is_staff" in request.POST

        if not username or not password or not role_id:
            messages.error(request, "Favor prenxe username, password no role.")
            return render(request, "user/user_form.html", {"roles": roles})

        if User.objects.filter(username__iexact=username).exists():
            messages.error(request, f'Username "{username}" iha ona. Favor hili naran seluk.')
            return render(request, "user/user_form.html", {"roles": roles})

        try:
            validate_password(password)
            role = get_object_or_404(Group, id=role_id)

            with transaction.atomic():
                new_user = User.objects.create_user(
                    username=username,
                    email=email,
                    password=password,
                    is_staff=is_staff,
                )
                new_user.groups.add(role)
                record_audit_log(
                    actor=request.user,
                    action="CREATE_USER",
                    target_username=new_user.username,
                    details=f'Konta foun kria ho role "{role.name}".',
                )

            messages.success(request, "Konta utilizador foun kria ho susesu.")
            return redirect(USER_LIST_URL_NAME)
        except ValidationError as erro:
            for mensajen in erro.messages:
                messages.error(request, mensajen)
        except IntegrityError:
            messages.error(request, "Konta la konsege kria. Favor verifika dadus no koko fali.")

    return render(request, "user/user_form.html", {"roles": roles})


@admin_required
def user_edit_view(request, user_id):
    user_obj = get_object_or_404(User, id=user_id)
    roles = Group.objects.all().order_by("name")
    current_role = user_obj.groups.first()

    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        email = request.POST.get("email", "").strip().lower()
        password = request.POST.get("password", "")
        role_id = request.POST.get("role_id", "").strip()
        is_staff = "is_staff" in request.POST

        if not username or not role_id:
            messages.error(request, "Favor prenxe username no hili role.")
            return render(
                request,
                "user/user_form.html",
                {
                    "roles": roles,
                    "edit_user": user_obj,
                    "selected_role_id": role_id,
                },
            )

        if User.objects.filter(username__iexact=username).exclude(id=user_obj.id).exists():
            messages.error(request, f'Username "{username}" uza ona husi utilizador seluk.')
            return render(
                request,
                "user/user_form.html",
                {
                    "roles": roles,
                    "edit_user": user_obj,
                    "selected_role_id": role_id,
                },
            )

        try:
            role = get_object_or_404(Group, id=role_id)
            if password:
                validate_password(password, user=user_obj)

            old_username = user_obj.username
            old_roles = list(user_obj.groups.values_list("name", flat=True))

            if (
                _is_last_admin_user(user_obj)
                and not _is_protected_admin_group(role)
                and not user_obj.is_superuser
            ):
                messages.error(
                    request,
                    "La bele hasai role administradór husi konta administradór ikus iha sistema.",
                )
                return redirect(USER_LIST_URL_NAME)

            with transaction.atomic():
                user_obj.username = username
                user_obj.email = email
                user_obj.is_staff = is_staff
                if password:
                    user_obj.set_password(password)
                user_obj.save()
                user_obj.groups.set([role])

                changes = []
                if old_username != username:
                    changes.append(f'Username "{old_username}" -> "{username}".')
                if old_roles != [role.name]:
                    changes.append(f'Role muda ba "{role.name}".')
                if password:
                    changes.append("Password atualiza.")

                record_audit_log(
                    actor=request.user,
                    action="UPDATE_USER",
                    target_username=user_obj.username,
                    details=" ".join(changes) if changes else "Dadus utilizador atualiza.",
                )

            messages.success(request, f'Dadus utilizador "{username}" atualiza ho susesu.')
            return redirect(USER_LIST_URL_NAME)
        except ValidationError as erro:
            for mensajen in erro.messages:
                messages.error(request, mensajen)
        except IntegrityError:
            messages.error(request, "Atualizasaun la konsege. Favor verifika dadus.")

    return render(
        request,
        "user/user_form.html",
        {
            "roles": roles,
            "edit_user": user_obj,
            "selected_role_id": str(current_role.id) if current_role else "",
        },
    )

@admin_required
@require_POST
def user_delete_view(request, user_id):
    user_to_delete = get_object_or_404(User, id=user_id)

    if request.user.id == user_to_delete.id:
        messages.error(request, "Ita labele hamos konta ne'ebe ita uza hela.")
        return redirect(USER_LIST_URL_NAME)

    if user_to_delete.is_superuser:
        messages.error(request, "Konta superuser labele hamos liuhusi menu ida ne'e.")
        return redirect(USER_LIST_URL_NAME)

    if _is_last_admin_user(user_to_delete):
        messages.error(request, "Konta administradór ikus labele hamos.")
        return redirect(USER_LIST_URL_NAME)

    username = user_to_delete.username
    with transaction.atomic():
        user_to_delete.delete()
        record_audit_log(
            actor=request.user,
            action="DELETE_USER",
            target_username=username,
            details="Konta utilizador hamos husi sistema.",
        )

    messages.success(request, f'Konta utilizador "{username}" hamos ho susesu.')
    return redirect(USER_LIST_URL_NAME)


# ============================================================
# 3. MANAJEMEN ROLE & PERMISSION
# ============================================================

@admin_required
def role_list_view(request):
    if request.method == "POST":
        role_name = request.POST.get("role_name", "").strip()
        perm_ids = request.POST.getlist("permissions")

        if not role_name:
            messages.error(request, "Favor hatama naran role.")
            return redirect(ROLE_LIST_URL_NAME)

        existing_role = Group.objects.filter(name__iexact=role_name).first()
        try:
            valid_permissions = Permission.objects.filter(id__in=perm_ids)
            with transaction.atomic():
                if existing_role:
                    role = existing_role
                    created = False
                else:
                    role = Group.objects.create(name=role_name)
                    created = True
                role.permissions.set(valid_permissions)

                record_audit_log(
                    actor=request.user,
                    action="CREATE_ROLE" if created else "UPDATE_ROLE",
                    target_username=role.name,
                    details=(
                        f'Role "{role.name}" '
                        f'{"kria" if created else "atualiza"} '
                        f"({valid_permissions.count()} permissions)."
                    ),
                )

            if created:
                messages.success(request, f'Role "{role_name}" kria ho susesu.')
            else:
                messages.success(request, f'Permisaun ba role "{role.name}" atualiza ho susesu.')
        except IntegrityError:
            messages.error(request, "La konsege rai role. Favor verifika dadus.")

        return redirect(ROLE_LIST_URL_NAME)

    roles = Group.objects.prefetch_related("permissions").all().order_by("name")
    permissions = Permission.objects.select_related("content_type").all()
    return render(request, "user/role_list.html", {"roles": roles, "permissions": permissions})


@admin_required
def role_edit_view(request, role_id):
    role_obj = get_object_or_404(Group, id=role_id)
    if request.method != "POST":
        return redirect(ROLE_LIST_URL_NAME)

    role_name = request.POST.get("role_name", "").strip()
    perm_ids = request.POST.getlist("permissions")

    if not role_name:
        messages.error(request, "Favor hatama naran role.")
        return redirect(ROLE_LIST_URL_NAME)

    if _is_protected_admin_group(role_obj) and role_name.lower() not in ADMIN_GROUP_NAMES:
        messages.error(request, "Naran role administradór prinsipál labele troka ba naran seluk.")
        return redirect(ROLE_LIST_URL_NAME)

    if Group.objects.filter(name__iexact=role_name).exclude(id=role_obj.id).exists():
        messages.error(request, f'Naran role "{role_name}" uza ona.')
        return redirect(ROLE_LIST_URL_NAME)

    valid_permissions = Permission.objects.filter(id__in=perm_ids)
    try:
        with transaction.atomic():
            old_name = role_obj.name
            role_obj.name = role_name
            role_obj.save()
            role_obj.permissions.set(valid_permissions)

            record_audit_log(
                actor=request.user,
                action="UPDATE_ROLE",
                target_username=role_obj.name,
                details=f'Role "{old_name}" -> "{role_name}" ({valid_permissions.count()} permissions).',
            )

        messages.success(request, f'Role "{role_name}" atualiza ho susesu.')
    except IntegrityError:
        messages.error(request, "La konsege atualiza role. Favor koko fali.")

    return redirect(ROLE_LIST_URL_NAME)


@admin_required
@require_POST
def role_delete_view(request, role_id):
    role_obj = get_object_or_404(Group, id=role_id)

    if _is_protected_admin_group(role_obj):
        messages.error(request, "Role administradór prinsipál labele hamos liuhusi menu ida ne'e.")
        return redirect(ROLE_LIST_URL_NAME)

    role_name = role_obj.name
    with transaction.atomic():
        role_obj.delete()
        record_audit_log(
            actor=request.user,
            action="DELETE_ROLE",
            target_username=role_name,
            details="Role hamos husi sistema.",
        )

    messages.success(request, f'Role "{role_name}" hamos ho susesu.')
    return redirect(ROLE_LIST_URL_NAME)


@admin_required
def login_activity_view(request):
    q = request.GET.get("q", "").strip()[:100]
    action = request.GET.get("action", "").strip().lower()

    activities = LoginActivity.objects.select_related("user").order_by("-created_at")
    if q:
        activities = activities.filter(
            Q(user__username__icontains=q)
            | Q(ip_address__icontains=q)
            | Q(user_agent__icontains=q)
        )
    if action in ("login", "logout"):
        activities = activities.filter(action=action)
    else:
        action = ""

    paginator = Paginator(activities, 15)
    page_obj = paginator.get_page(request.GET.get("page"))

    return render(request, "login_activity.html", {
        "page_obj": page_obj,
        "q": q,
        "selected_action": action,
        "total_events": LoginActivity.objects.count(),
        "total_login": LoginActivity.objects.filter(action="login").count(),
        "total_logout": LoginActivity.objects.filter(action="logout").count(),
    })


@admin_required
def audit_log_view(request):
    q = request.GET.get("q", "").strip()[:100]
    action = request.GET.get("action", "").strip()[:50]

    logs = UserActivityLog.objects.select_related("actor").order_by("-created_at")
    if q:
        logs = logs.filter(
            Q(actor__username__icontains=q)
            | Q(target_username__icontains=q)
            | Q(action__icontains=q)
            | Q(details__icontains=q)
        )
    if action:
        logs = logs.filter(action=action)

    action_options = UserActivityLog.objects.order_by().values_list("action", flat=True).distinct()
    paginator = Paginator(logs, 15)
    page_obj = paginator.get_page(request.GET.get("page"))

    return render(request, "audit_log.html", {
        "page_obj": page_obj,
        "q": q,
        "selected_action": action,
        "action_options": action_options,
        "total_logs": UserActivityLog.objects.count(),
        "total_actors": UserActivityLog.objects.filter(actor__isnull=False).values("actor_id").distinct().count(),
    })