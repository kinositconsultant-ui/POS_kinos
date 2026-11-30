from django.shortcuts import render

from produtu.form import *
from produtu.models import Produtu


def laporan_stok_kritis(request):
    # Produk yang stoknya menipis (stok 1 sampai 20 pcs)
    stok_menipis = Produtu.objects.filter(
        is_active=True, 
        stok_agora__gt=0, 
        stok_agora__lte=20
    ).order_by('stok_agora')
    
    # Produk yang stoknya sudah habis total (0 atau minus)
    stok_habis = Produtu.objects.filter(
        is_active=True, 
        stok_agora__lte=0
    ).order_by('naran')

    # Buat string ID koma untuk fitur Restock All di masing-masing tabel
    ids_menipis = ",".join(str(p.id) for p in stok_menipis)
    ids_habis = ",".join(str(p.id) for p in stok_habis)

    context = {
        'title': 'Monitor Stock Menus / hotu',
        'stok_menipis': stok_menipis,
        'stok_habis': stok_habis,
        'ids_menipis': ids_menipis,
        'ids_habis': ids_habis,
    }
    return render(request, 'operasional/stock_kritis.html', context)
