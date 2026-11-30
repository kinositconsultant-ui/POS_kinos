from django.contrib.auth.decorators import login_required
from django.db.models import F, Sum
from django.shortcuts import render

from produtu.models import Kategoria, Marka, Produtu


@login_required
def stock_sasan_view(request):
    # Ambil filter dari request GET
    ktg_id = request.GET.get('kategoria')
    marka_id = request.GET.get('marka')
    status_stok = request.GET.get('status')
    search_q = request.GET.get('q', '').strip()

    # Query dasar untuk produk aktif
    produk_qs = Produtu.objects.filter(is_active=True)

    # Filter Kategoria
    if ktg_id:
        produk_qs = produk_qs.filter(kategoria_id=ktg_id)

    # Filter Marka
    if marka_id:
        produk_qs = produk_qs.filter(marka_id=marka_id)

    # Filter Status Stok
    if status_stok == 'menipis':
        produk_qs = produk_qs.filter(stok_agora__gt=0, stok_agora__lte=20)
    elif status_stok == 'habis':
        produk_qs = produk_qs.filter(stok_agora__lte=0)
    elif status_stok == 'seguru':
        produk_qs = produk_qs.filter(stok_agora__gt=20)

    # Pencarian Kata Kunci
    if search_q:
        produk_qs = produk_qs.filter(naran__icontains=search_q)

    # Urutkan berdasarkan nama produk
    produk_qs = produk_qs.order_by('naran')

    # Ringkasan Statistik Stok
    total_variasi = produk_qs.count()
    total_fisik_stok = produk_qs.aggregate(total=Sum('stok_agora'))['total'] or 0
    total_nilai_aset = produk_qs.aggregate(
        total_val=Sum(F('stok_agora') * F('folin_sosa'))
    )['total_val'] or 0.00

    # Master Data untuk Filter Dropdown
    kategorias = Kategoria.objects.all().order_by('naran')
    markas = Marka.objects.all().order_by('naran')

    context = {
        'title': 'Stock Sasan (Inventory Stock Report)',
        'data_stok': produk_qs,
        'kategorias': kategorias,
        'markas': markas,
        'selected_ktg': int(ktg_id) if ktg_id and ktg_id.isdigit() else '',
        'selected_marka': int(marka_id) if marka_id and marka_id.isdigit() else '',
        'selected_status': status_stok or '',
        'search_q': search_q,
        'total_variasi': total_variasi,
        'total_fisik_stok': total_fisik_stok,
        'total_nilai_aset': total_nilai_aset,
    }
    return render(request, 'operasional/stock_sasan.html', context)