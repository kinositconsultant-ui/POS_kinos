from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.core.exceptions import PermissionDenied
from django.db.models import Count, F, Sum
from django.shortcuts import redirect, render

from produtu.models import Produtu
from vendas.models import Penjualan

try:
    from account.permissions import is_admin
except ImportError:
    def is_admin(user):
        if not user.is_authenticated or not user.is_active:
            return False
        return (
            user.is_superuser
            or user.groups.filter(
                name__in=["Admin", "Administrator"]
            ).exists()
        )


@login_required(login_url="account:login")
def home(request):
    """Hatudu dashboard tuir role utilizador."""

    user = request.user

    user_groups_lower = {
        name.lower()
        for name in user.groups.values_list("name", flat=True)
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

    jumlah_stok_kritik = stok_habis_count + stok_menipis_count

    # Lista produtu ne'ebe presiza restock.
    produk_kritis = list(
        produtos.filter(
            stok_agora__lte=F("stok_minimum")
        ).order_by("stok_agora", "naran")[:10]
    )

    chart_labels = [produto.naran for produto in produk_kritis]
    chart_data = [max(produto.stok_agora, 0) for produto in produk_kritis]

    # Dadus ba chart distribuisaun stock.
    stock_status_labels = [
        "Stock Normal",
        "Stock Menus",
        "Stock Hotu",
    ]

    stock_status_data = [
        produtos.filter(stok_agora__gt=F("stok_minimum")).count(),
        stok_menipis_count,
        stok_habis_count,
    ]

    context = {
        "title": "Dashboard",
        "total_products": total_products,
        "jumlah_stok_kritik": jumlah_stok_kritik,
        "jumlah_stok_kritis": jumlah_stok_kritik,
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