from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib import messages
from django.http import JsonResponse
from django.db import transaction
import datetime
from decimal import Decimal
import uuid

from vendas.models import Penjualan, PenjualanItem, Invoice, Customer
from vendas.form import FormPenjualan
from produtu.models import Produtu 
from finansas.models import KasTama
from inventory.models import StockSai

# ==========================================
# DAFTAR TRANSAKSI PENJUALAN
# ==========================================
def show_penjualan(request):
    user = request.user
    if not user.is_superuser and any('armazen' in g.name.lower() for g in user.groups.all()):
        return redirect('home')
    
    data = Penjualan.objects.all().order_by('-data_penjualan')
    context = {'title': 'Data Penjualan (POS)', 'data': data}
    return render(request, 'vendas/faan_list.html', context)

# ==========================================
# HALAMAN UTAMA POS KASIR (INPUT BARANG)
# ==========================================
@login_required
@permission_required('vendas.add_penjualan', raise_exception=True)
def add_penjualan(request):
    if request.method == 'POST':
        produk_ids = request.POST.getlist('produk_id[]')
        qtys = request.POST.getlist('qty[]')
        
        if not produk_ids or len(produk_ids) == 0:
            return redirect('add_penjualan')

        post_data = request.POST.copy()
        if not post_data.get('no_faan'):
            unique_code = uuid.uuid4().hex[:4].upper()
            post_data['no_faan'] = f"NF-{datetime.datetime.now().strftime('%Y%m%d%H%M%S')}-{unique_code}"
        
        try:
            with transaction.atomic():
                # 1. Buat Header Penjualan
                customer_id = post_data.get('customer')
                customer_obj = Customer.objects.filter(id=customer_id).first() if customer_id else None
                
                penjualan = Penjualan.objects.create(
                    no_penjualan=post_data.get('no_faan'),
                    customer=customer_obj,
                    metode_pagamentu=post_data.get('metode_pagamentu', 'CASH'),
                    selu_ona=Decimal(str(post_data.get('selu_ona') or 0)),
                    user=request.user if request.user.is_authenticated else None
                )
                
                grand_total_belanja = Decimal('0.00')
                
                # 2. Proses Item Belanja & Potong Stok
                for p_id, qty in zip(produk_ids, qtys):
                    if p_id and qty:  
                        produk = Produtu.objects.get(id=p_id)
                        jumlah_qty = int(qty)
                        
                        # Cek stok
                        stok_tersedia = int(getattr(produk, 'stok_agora', None) or getattr(produk, 'stok', 0))
                        if jumlah_qty > stok_tersedia:
                            raise ValueError(f"Stok produtu '{produk.naran}' la to'o! (Restante stok: {stok_tersedia})")

                        # Kurangi stok
                        if hasattr(produk, 'stok_agora'):
                            produk.stok_agora -= jumlah_qty
                        elif hasattr(produk, 'stok'):
                            produk.stok -= jumlah_qty
                        produk.save()

                        # ========================================================
                        # 👇 2. CODE ATU RAI OTOMATIS ITEM NE'EBE FA'AN ONA IHA MENU STOCK SAI
                        # ========================================================
                        StockSai.objects.create(
                            produtu=produk,
                            kuantidade=jumlah_qty,
                            katalestu=f"Vendas Automatiku Kasir - No. Nota: {penjualan.no_penjualan}",
                            operador=request.user if request.user.is_authenticated else None
                        )
                        # ========================================================
                        
                        # Ambil harga satuan
                        harga_produk = Decimal(str(getattr(produk, 'folin_faan', None) or getattr(produk, 'folin', None) or getattr(produk, 'harga', 0)))
                        subtotal_item = harga_produk * jumlah_qty
                        grand_total_belanja += subtotal_item  
                        
                        # Simpan ke PenjualanItem
                        PenjualanItem.objects.create(
                            penjualan=penjualan,
                            produtu=produk,
                            kuantidade=jumlah_qty,
                            folin_faan=harga_produk,
                            subtotal=subtotal_item
                        )
                
                # 3. Update Total & Troku
                selu_ona_val = Decimal(str(post_data.get('selu_ona') or 0))
                penjualan.total_folin = grand_total_belanja  
                penjualan.selu_ona = selu_ona_val
                penjualan.troku = max(Decimal('0.00'), selu_ona_val - grand_total_belanja)
                penjualan.save() 
                
                # 4. Logika Invoice (Piutang dihapus karena menu Hutang & Piutang dihapus)
                no_inv_otomatis = f"INV-{datetime.datetime.now().strftime('%Y%m%d')}-{penjualan.id}"
                
                if penjualan.metode_pagamentu == 'DEVE':
                    status_invoice = 'UNPAID'  
                else:
                    status_invoice = 'PAID'   
                
                invoice = Invoice.objects.create(
                    penjualan=penjualan,
                    no_invoice=no_inv_otomatis,
                    data_vencimento=datetime.date.today(),
                    status=status_invoice
                )
                
                # 5. Catat Kas Masuk jika bukan Deve
                if penjualan.metode_pagamentu != 'DEVE':
                    KasTama.objects.create(
                        data_transaksaun=datetime.date.today(),
                        deskrisaun=f"Pagamentu husi Kasir - No: {penjualan.no_penjualan} ({penjualan.metode_pagamentu})",
                        nominal=grand_total_belanja,
                        sumber=f"Kasir: {request.user.username if request.user.is_authenticated else 'Sistem'}"
                    )

                messages.success(request, f"Pagamentu Susesu! Invoice {no_inv_otomatis} Rai Otomatis.")
                return redirect('invoice_detail', pk=invoice.id)

        except Exception as e:
            messages.error(request, f"Atensaun iha problema wainhira rai pagamentu: {str(e)}")
            return redirect('add_penjualan')
            
    else:
        form = FormPenjualan()
            
    list_barang = Produtu.objects.filter(is_active=True, stok_agora__gt=0).order_by('naran') if hasattr(Produtu, 'is_active') else Produtu.objects.all().order_by('naran')
    
    context = {
        'form': form,
        'title': 'POS KASIR (Pagamentu ba Item Sira)',
        'list_produk': list_barang 
    }
    return render(request, 'vendas/pos_form.html', context)

# ==========================================
# EDIT & HAPUS PENJUALAN
# ==========================================
def edit_penjualan(request, pk):
    obj = get_object_or_404(Penjualan, pk=pk)
    if request.method == 'POST':
        form = FormPenjualan(request.POST, instance=obj)
        if form.is_valid():
            form.save()
            messages.success(request, 'Update dadus ho sussesu!')
            return redirect('faan_list')
    else:
        form = FormPenjualan(instance=obj)
    return render(request, 'formulir/form.html', {'form': form, 'title': 'Edit Penjualan'})

def delete_penjualan(request, pk):
    obj = get_object_or_404(Penjualan, pk=pk)
    obj.delete()
    messages.success(request, 'Hamos Dadus ho susessu !')
    return redirect('faan_list')

# ==========================================
# API PENDETEKSI PRODUK (UNTUK JAVASCRIPT KASIR)
# ==========================================
@login_required
def get_produtu_detail(request, produtu_id):
    try:
        produk = Produtu.objects.get(id=produtu_id)
        harga = float(getattr(produk, 'folin_faan', None) or getattr(produk, 'folin', None) or getattr(produk, 'harga', 0))
        stok = int(getattr(produk, 'stok_agora', None) or getattr(produk, 'stok', 0))
        return JsonResponse({
            'success': True,
            'harga': harga, 
            'stok': stok        
        })
    except Produtu.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'Sasan laiha'}, status=404)
