from django.shortcuts import render
from django.db.models import Sum, Count, F, ExpressionWrapper, DecimalField
from inventory.models import *
from vendas.models import *
from produtu.models import Produtu
from finansas.models import KasSai
from django.utils.timezone import now

# 1. Laporan Penjualan (Vendas)
def report_vendas(request):
    data = Penjualan.objects.all().order_by('-data_penjualan')
    total_penjualan = data.aggregate(total=Sum('total_folin'))['total'] or 0
    
    context = {
        'title': 'Relatorio Vendas (Report Faan)',
        'data': data,
        'total_penjualan': total_penjualan,
    }
    return render(request, 'report/report_vendas.html', context)

# 2. Laporan Pembelian (Sosa / PO)
def report_sosa(request):
    data = PurchaseOrder.objects.all().order_by('-data_order')
    total_pembelian = data.aggregate(total=Sum('total_folin'))['total'] or 0
    
    context = {
        'title': 'Relatorio Sosa (Report Sosa / PO)',
        'data': data,
        'total_pembelian': total_pembelian,
    }
    return render(request, 'report/report_sosa.html', context)

# 3. Laporan Inventory (Stok Barang)
def report_inventory(request):
    data = Produtu.objects.all().order_by('naran')
    total_stok = data.aggregate(total=Sum('stok_agora'))['total'] or 0
    
    context = {
        'title': 'Relatorio Inventory (Report Stock-Sasan)',
        'data': data,
        'total_stok': total_stok,
    }
    return render(request, 'report/report_inventory.html', context)

# 4. Laporan Profit (Keuntungan Real / Financial Report)
def report_profit(request):
    current_date = now()
    selected_bulan = request.GET.get('bulan', str(current_date.month))
    selected_tahun = request.GET.get('tahun', str(current_date.year))

    # 1. Filter Penjualan berdasarkan Bulan & Tahun
    penjualan_list = Penjualan.objects.all()
    if selected_bulan and selected_tahun:
        penjualan_list = penjualan_list.filter(
            data_penjualan__month=selected_bulan,
            data_penjualan__year=selected_tahun
        )

    item_penjualan = PenjualanItem.objects.filter(penjualan__in=penjualan_list)

    total_pendapatan = penjualan_list.aggregate(total=Sum('total_folin'))['total'] or 0
    total_modal_barang = 0
    rekap_produk = {}

    for item in item_penjualan:
        prod = item.produtu
        if not prod:
            continue
        
        qty = item.kuantidade
        harga_jual = item.folin_faan if hasattr(item, 'folin_faan') else (item.subtotal / qty if qty > 0 else 0)
        subtotal_jual = item.subtotal
        
        modal_satuan = prod.folin_sosa or 0
        subtotal_modal = qty * modal_satuan
        total_modal_barang += subtotal_modal

        prod_id = prod.id
        if prod_id not in rekap_produk:
            rekap_produk[prod_id] = {
                'naran': prod.naran,
                'folin_sosa': modal_satuan,
                'folin_faan': harga_jual,
                'terjual': 0,
                'total_penjualan': 0,
                'total_modal': 0,
                'profit': 0
            }
        
        rekap_produk[prod_id]['terjual'] += qty
        rekap_produk[prod_id]['total_penjualan'] += subtotal_jual
        rekap_produk[prod_id]['total_modal'] += subtotal_modal
        rekap_produk[prod_id]['profit'] = rekap_produk[prod_id]['total_penjualan'] - rekap_produk[prod_id]['total_modal']

    # 2. Ambil Total Pengeluaran Kas Sai (Termasuk Gaji Karyawan, Operasional, dll) pada Bulan & Tahun tersebut
    kas_sai_list = KasSai.objects.all()
    if selected_bulan and selected_tahun:
        kas_sai_list = kas_sai_list.filter(
            data_transaksaun__month=selected_bulan,
            data_transaksaun__year=selected_tahun
        )
    total_pengeluaran_kas_sai = kas_sai_list.aggregate(total=Sum('nominal'))['total'] or 0

    # 3. Hitung Net Profit Real (Pendapatan - Modal Barang - Kas Sai/Gaji/Operasional)
    # Catatan: Jika Pembelian Stok sudah tercatat otomatis di Kas Sai, kita kurangi Kas Sai secara total. 
    # (Atau jika ingin menghindari double counting antara Modal Barang Terjual dan Pembelian Stok PO, 
    #  biasanya Kas Sai mencakup operasional & gaji, sementara modal barang dihitung dari HPP).
    # Mari kita gunakan formula bisnis bersih: Net Profit = Pendapatan - Modal Barang (HPP) - Pengeluaran Operasional/Gaji (Kas Sai selain pembelian stok)
    
    total_operasional_gaji = kas_sai_list.exclude(kategoria='Sosa Stock').aggregate(total=Sum('nominal'))['total'] or 0
    
    net_profit = total_pendapatan - total_modal_barang - total_operasional_gaji
    produk_profit_list = list(rekap_produk.values())

    bulan_choices = [
        ('1', 'Janeiru'), ('2', 'Fevereiru'), ('3', 'Marsu'), ('4', 'Abril'),
        ('5', 'Maiu'), ('6', 'Junhu'), ('7', 'Julhu'), ('8', 'Agustu'),
        ('9', 'Setembru'), ('10', 'Outubru'), ('11', 'Novembru'), ('12', 'Dezembru')
    ]
    tahun_choices = [str(current_date.year), str(current_date.year - 1), str(current_date.year - 2)]

    context = {
        'title': 'Relatorio Profit (Report Finansial Real)',
        'produk_profit_list': produk_profit_list,
        'total_pendapatan': total_pendapatan,
        'total_modal': total_modal_barang,
        'total_pengeluaran': total_operasional_gaji, # Ditampilkan juga di template jika butuh
        'net_profit': net_profit,
        'selected_bulan': selected_bulan,
        'selected_tahun': selected_tahun,
        'bulan_choices': bulan_choices,
        'tahun_choices': tahun_choices,
    }
    return render(request, 'report/report_profit.html', context)

# 5. Laporan Kasir
def report_kasir(request):
    rekap_kasir = Penjualan.objects.values('user__username').annotate(
        total_transaksi=Count('id'),
        total_penjualan=Sum('total_folin')
    ).order_by('-total_penjualan')

    context = {
        'title': 'Relatorio Kasir (Report Pagamentu Kasir)',
        'rekap_kasir': rekap_kasir,
    }
    return render(request, 'report/report_kasir.html', context)