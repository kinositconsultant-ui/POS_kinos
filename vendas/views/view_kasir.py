from django.contrib.auth.decorators import login_required
from django.db.models import Count, Sum
from django.shortcuts import render
from django.utils import timezone

from vendas.models import *


@login_required
def dashboard_kasir(request):
    today = timezone.now().date()

    # Filter transaksi keseluruhan hari ini
    transaksi_hari_ini = Penjualan.objects.filter(data_penjualan__date=today)
    total_omset = transaksi_hari_ini.aggregate(Sum('total_folin'))['total_folin__sum'] or 0
    total_transaksi = transaksi_hari_ini.count()

    # 🚀 Filter transaksi khusus kasir yang sedang login hari ini
    transaksi_saya = transaksi_hari_ini.filter(user=request.user)
    omset_saya = transaksi_saya.aggregate(Sum('total_folin'))['total_folin__sum'] or 0
    jumlah_transaksi_saya = transaksi_saya.count()

    # Tentukan Shift Kasir (Bisa disesuaikan berdasarkan username atau waktu)
    username_lower = request.user.username.lower()
    if "kasir2" in username_lower or "2" in username_lower:
        nama_shift = "Shift Kasir 2"
    else:
        nama_shift = "Shift Kasir 1"

    # Ambil 5 transaksi terakhir hari ini
    transaksi_terakhir = transaksi_hari_ini.order_by('-data_penjualan')[:5]

    context = {
        'total_omset': total_omset,
        'total_transaksi': total_transaksi,
        'omset_saya': omset_saya,
        'jumlah_transaksi_saya': jumlah_transaksi_saya,
        'nama_shift': nama_shift,
        'transaksi_terakhir': transaksi_terakhir,
        'today': today,
        'jam_login': timezone.now(),
    }

    return render(request, 'kasir/dashboard_kasir.html', context)


