from functools import wraps

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User, Group, Permission
from django.core.exceptions import PermissionDenied, ValidationError
from django.contrib.auth.password_validation import validate_password
from django.db import IntegrityError, transaction
from django.db.models import Sum, Count, F
from django.views.decorators.http import require_POST

from produtu.models import Produtu
from vendas.models import Penjualan


# ============================================================
# 1. VERIFIKA ROLE ADMINISTRADOR
# ============================================================

def is_admin(user):
    """Verifika se utilizador iha direitu administradór."""
    if not user.is_authenticated or not user.is_active:
        return False

    return (
        user.is_superuser
        or user.groups.filter(
            name__in=["Admin", "Administrator"]
        ).exists()
    )


def admin_required(view_func):
    """Permite asesu ba administradór de'it."""

    @wraps(view_func)
    @login_required(login_url="login")
    def wrapper(request, *args, **kwargs):
        if not is_admin(request.user):
            raise PermissionDenied

        return view_func(request, *args, **kwargs)

    return wrapper


# ============================================================
# 2. LOGIN
# ============================================================

def login_view(request):
    """Autentika utilizador atu tama ba sistema."""

    if request.user.is_authenticated:
        return redirect("home")

    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")

        if not username or not password:
            messages.error(
                request,
                "Favor hatama username no password."
            )
            return render(request, "login.html")

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None and user.is_active:
            login(request, user)
            return redirect("home")

        messages.error(
            request,
            "Username ka password sala. Favor koko fali."
        )

    return render(request, "login.html")


# ============================================================
# 3. DASHBOARD
# ============================================================

@login_required(login_url="login")
def home(request):
    """Hatudu dashboard tuir role utilizador."""

    user = request.user

    user_groups = set(
        user.groups.values_list("name", flat=True)
    )
    user_groups_lower = {
        name.lower() for name in user_groups
    }

    # Kasir ba dashboard kasir.
    is_kasir = bool(
        user_groups_lower.intersection(
            {"staff", "kasir", "kaixa"}
        )
    )

    if is_kasir and not user.is_superuser:
        return redirect("dashboard_kasir")

    # Identifika utilizador Armazen/Logistika.
    is_armazen = bool(
        user_groups_lower.intersection(
            {"armazen", "logistik", "gudang"}
        )
    )

    # Produtu ativu de'it.
    produtos = Produtu.objects.filter(is_active=True)

    total_products = produtos.count()

    # Stock hotu: quantidade zero ka menus.
    stok_habis_count = produtos.filter(
        stok_agora__lte=0
    ).count()

    # Stock menus: stock pozitivu maibe to'o limite minimum.
    stok_menipis_count = produtos.filter(
        stok_agora__gt=0,
        stok_agora__lte=F("stok_minimum")
    ).count()

    jumlah_stok_kritik = (
        stok_habis_count + stok_menipis_count
    )

    # Lista produtu ne'ebe presiza restock.
    produk_kritis = produtos.filter(
        stok_agora__lte=F("stok_minimum")
    ).order_by("stok_agora", "naran")[:10]

    chart_labels = [
        produto.naran for produto in produk_kritis
    ]
    chart_data = [
        max(produto.stok_agora, 0)
        for produto in produk_kritis
    ]

    # Dadus ba chart distribuisaun stock.
    stock_status_labels = [
        "Stock Normal",
        "Stock Menus",
        "Stock Hotu",
    ]

    stock_status_data = [
        produtos.filter(
            stok_agora__gt=F("stok_minimum")
        ).count(),
        stok_menipis_count,
        stok_habis_count,
    ]

    # Kontestu komum ba dashboard.
    context = {
        "title": "Dashboard",
        "total_products": total_products,

        # Variavel rua ne'e ajuda template ne'ebe uza naran diferente.
        "jumlah_stok_kritis": jumlah_stok_kritik,
        "jumlah_stok_kritik": jumlah_stok_kritik,
        "jumlah_stok_kritiku": jumlah_stok_kritik,

        "stok_menipis_count": stok_menipis_count,
        "stok_habis_count": stok_habis_count,
        "produk_kritis_list": produk_kritis,
        "chart_labels": chart_labels,
        "chart_data": chart_data,
        "stock_status_labels": stock_status_labels,
        "stock_status_data": stock_status_data,
    }

    # Dashboard ba Armazen/Logistika.
    if is_armazen and not is_admin(user):
        context.update({
            "role": "Armazen",
            "total_revenue": 0,
            "total_orders": 0,
            "total_users": 0,
            "recent_orders": [],
        })

        return render(request, "home.html", context)

    # Utilizador seluk tenke administradór.
    if not is_admin(user):
        raise PermissionDenied

    # Rezumu vendas ba administradór.
    vendas_agg = Penjualan.objects.aggregate(
        total_orders=Count("id"),
        total_revenue=Sum("total_folin"),
    )

    context.update({
        "role": "Admin",
        "total_orders": vendas_agg["total_orders"] or 0,
        "total_revenue": vendas_agg["total_revenue"] or 0,
        "total_users": User.objects.count(),
        "recent_orders": list(
            Penjualan.objects.order_by(
                "-data_penjualan"
            )[:5]
        ),
    })

    return render(request, "home.html", context)


# ============================================================
# 4. LOGOUT
# ============================================================

@login_required(login_url="login")
@require_POST
def logout_view(request):
    """Hasai utilizador husi sistema ho seguransa."""

    logout(request)

    messages.success(
        request,
        "Ita sai ona husi sistema."
    )

    return redirect("login")


# ============================================================
# 5. LISTA NO KRIA UTILIZADOR
# ============================================================

@admin_required
def user_list_view(request):
    """Hatudu lista utilizador no kria konta foun."""

    if request.method == "POST":
        username = request.POST.get(
            "username", ""
        ).strip()
        email = request.POST.get(
            "email", ""
        ).strip()
        password = request.POST.get("password", "")
        role_id = request.POST.get(
            "role_id", ""
        ).strip()
        is_staff = "is_staff" in request.POST

        if not username or not password or not role_id:
            messages.error(
                request,
                "Favor prenxe username, password no role."
            )
            return redirect("user_list")

        if User.objects.filter(
            username__iexact=username
        ).exists():
            messages.error(
                request,
                f'Username "{username}" iha ona. '
                "Favor hili naran seluk."
            )
            return redirect("user_list")

        try:
            validate_password(password)

            role = get_object_or_404(
                Group,
                id=role_id
            )

            with transaction.atomic():
                new_user = User.objects.create_user(
                    username=username,
                    email=email,
                    password=password,
                    is_staff=is_staff,
                )
                new_user.groups.add(role)

            messages.success(
                request,
                "Konta utilizador foun kria ho susesu."
            )

        except ValidationError as erro:
            for mensajen in erro.messages:
                messages.error(request, mensajen)

        except IntegrityError:
            messages.error(
                request,
                "Konta la konsege kria. "
                "Favor verifika dadus no koko fali."
            )

        return redirect("user_list")

    users = User.objects.all().prefetch_related("groups")
    roles = Group.objects.all()

    context = {
        "users": users,
        "roles": roles,
    }

    return render(
        request,
        "user/user_list.html",
        context
    )


# ============================================================
# 6. EDITA UTILIZADOR
# ============================================================

@admin_required
def user_edit_view(request, user_id):
    """Atualiza dadus utilizador ne'ebe eziste ona."""

    user_obj = get_object_or_404(
        User,
        id=user_id
    )

    if request.method != "POST":
        return redirect("user_list")

    username = request.POST.get(
        "username", ""
    ).strip()
    email = request.POST.get(
        "email", ""
    ).strip()
    password = request.POST.get("password", "")
    role_id = request.POST.get(
        "role_id", ""
    ).strip()
    is_staff = "is_staff" in request.POST

    if not username or not role_id:
        messages.error(
            request,
            "Favor prenxe username no hili role."
        )
        return redirect("user_list")

    if User.objects.filter(
        username__iexact=username
    ).exclude(id=user_obj.id).exists():
        messages.error(
            request,
            f'Username "{username}" uza ona husi utilizador seluk.'
        )
        return redirect("user_list")

    try:
        role = get_object_or_404(
            Group,
            id=role_id
        )

        if password:
            validate_password(
                password,
                user=user_obj
            )

        with transaction.atomic():
            user_obj.username = username
            user_obj.email = email
            user_obj.is_staff = is_staff

            if password:
                user_obj.set_password(password)

            user_obj.save()
            user_obj.groups.set([role])

        messages.success(
            request,
            f'Dadus utilizador "{username}" '
            "atualiza ho susesu."
        )

    except ValidationError as erro:
        for mensajen in erro.messages:
            messages.error(request, mensajen)

    except IntegrityError:
        messages.error(
            request,
            "Atualizasaun la konsege. "
            "Favor verifika dadus."
        )

    return redirect("user_list")


# ============================================================
# 7. HAMOS UTILIZADOR
# ============================================================

@admin_required
@require_POST
def user_delete_view(request, user_id):
    """Hamos konta utilizador tuir autorizasaun."""

    user_to_delete = get_object_or_404(
        User,
        id=user_id
    )

    # Labele hamos konta ne'ebe utilizador uza hela.
    if request.user.id == user_to_delete.id:
        messages.error(
            request,
            "Ita labele hamos konta ne'ebe ita uza hela."
        )
        return redirect("user_list")

    # Proteje konta superuser.
    if user_to_delete.is_superuser:
        messages.error(
            request,
            "Konta superuser labele hamos "
            "liuhusi menu ida ne'e."
        )
        return redirect("user_list")

    username = user_to_delete.username
    user_to_delete.delete()

    messages.success(
        request,
        f'Konta utilizador "{username}" hamos ho susesu.'
    )

    return redirect("user_list")


# ============================================================
# 8. LISTA NO KRIA ROLE
# ============================================================

@admin_required
def role_list_view(request):
    """Hatudu lista role no kria role foun."""

    if request.method == "POST":
        role_name = request.POST.get(
            "role_name", ""
        ).strip()
        perm_ids = request.POST.getlist("permissions")

        if not role_name:
            messages.error(
                request,
                "Favor hatama naran role."
            )
            return redirect("role_list")

        # Verifika naran role atu evita duplicasaun.
        existing_role = Group.objects.filter(
            name__iexact=role_name
        ).first()

        try:
            valid_permissions = Permission.objects.filter(
                id__in=perm_ids
            )

            with transaction.atomic():
                if existing_role:
                    role = existing_role
                    created = False
                else:
                    role = Group.objects.create(
                        name=role_name
                    )
                    created = True

                role.permissions.set(valid_permissions)

            if created:
                messages.success(
                    request,
                    f'Role "{role_name}" kria ho susesu.'
                )
            else:
                messages.success(
                    request,
                    f'Permisaun ba role "{role.name}" '
                    "atualiza ho susesu."
                )

        except IntegrityError:
            messages.error(
                request,
                "La konsege rai role. "
                "Favor verifika dadus."
            )

        return redirect("role_list")

    roles = Group.objects.prefetch_related(
        "permissions"
    ).all()

    permissions = Permission.objects.select_related(
        "content_type"
    ).all()

    context = {
        "roles": roles,
        "permissions": permissions,
    }

    return render(
        request,
        "user/role_list.html",
        context
    )


# ============================================================
# 9. EDITA ROLE NO PERMISAUN
# ============================================================

@admin_required
def role_edit_view(request, role_id):
    """Atualiza naran no permisaun role."""

    role_obj = get_object_or_404(
        Group,
        id=role_id
    )

    if request.method != "POST":
        return redirect("role_list")

    role_name = request.POST.get(
        "role_name", ""
    ).strip()
    perm_ids = request.POST.getlist("permissions")

    if not role_name:
        messages.error(
            request,
            "Favor hatama naran role."
        )
        return redirect("role_list")

    if Group.objects.filter(
        name__iexact=role_name
    ).exclude(id=role_obj.id).exists():
        messages.error(
            request,
            f'Naran role "{role_name}" uza ona.'
        )
        return redirect("role_list")

    valid_permissions = Permission.objects.filter(
        id__in=perm_ids
    )

    try:
        with transaction.atomic():
            role_obj.name = role_name
            role_obj.save()
            role_obj.permissions.set(valid_permissions)

        messages.success(
            request,
            f'Role "{role_name}" atualiza ho susesu.'
        )

    except IntegrityError:
        messages.error(
            request,
            "La konsege atualiza role. Favor koko fali."
        )

    return redirect("role_list")


# ============================================================
# 10. HAMOS ROLE
# ============================================================

@admin_required
@require_POST
def role_delete_view(request, role_id):
    """Hamos role ne'ebe la presiza ona."""

    role_obj = get_object_or_404(
        Group,
        id=role_id
    )

    # Proteje role administradór prinsipál.
    if role_obj.name.lower() in {
        "admin",
        "administrator",
    }:
        messages.error(
            request,
            "Role administradór prinsipál "
            "labele hamos liuhusi menu ida ne'e."
        )
        return redirect("role_list")

    role_name = role_obj.name
    role_obj.delete()

    messages.success(
        request,
        f'Role "{role_name}" hamos ho susesu.'
    )

    return redirect("role_list")
