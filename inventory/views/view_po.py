from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from inventory.models import *
from inventory.form import *
from finansas.form import KasSai

# ==========================================
# 1. MENAMPILKAN LIST PO (SHOW)
# ==========================================
def show_po(request):
    data = PurchaseOrder.objects.all().order_by('-data_order')
    context = {
        'title': 'Lista Purchase Order (PO)', 
        'data': data
    }
    return render(request, 'sosa/po_list.html', context)


# ===============code foun==============================

def add_po(request):
    product_id = request.GET.get('product') 
    product_ids = request.GET.get('products') 
    initial_data = []
    
    if product_ids:
        ids = [i.strip() for i in product_ids.split(',') if i.strip()]
        products = Produtu.objects.filter(id__in=ids)
        for p in products:
            initial_data.append({
                'produtu': p, 
                'folin': getattr(p, 'folin_sosa', 0),
                'kuantidade': 100  # Kuantidade default ba restock all
            })
    elif product_id:
        product_instance = get_object_or_404(Produtu, id=product_id)
        initial_data = [{'produtu': product_instance, 'folin': getattr(product_instance, 'folin_sosa', 0), 'kuantidade': 1}]

    # 🚀 Dinamis Formset agar extra mengikuti jumlah produk yang direstock (Restock All)
    DynamicItemFormSet = inlineformset_factory(
        PurchaseOrder, 
        PurchaseOrderItem,
        fields=['produtu', 'kuantidade', 'folin'],
        extra=len(initial_data) if initial_data else 3,
        widgets={
            'produtu': forms.Select(attrs={'class': 'form-control'}),
            'kuantidade': forms.NumberInput(attrs={'class': 'form-control', 'min': '1'}),
            'folin': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
        },
        can_delete=True
    )

    if request.method == 'POST':
        form = PurchaseOrderForm(request.POST)
        formset = DynamicItemFormSet(request.POST)
        
        if form.is_valid() and formset.is_valid():
            try:
                # 1. Simpan data induk PO dulu
                po = form.save(commit=False)
                po.total_folin = 0  
                po.save()
                
                # 2. Simpan semua item produk yang diinput
                items = formset.save(commit=False)
                total_akumulasi = 0
                
                for item in items:
                    if not item.produtu or not item.kuantidade:
                        continue
                        
                    item.po = po  
                    item.subtotal = item.kuantidade * item.folin
                    item.save()
                    total_akumulasi += item.subtotal
                    
                    # 🚀 Otomatis tambahkan stok produk saat PO disimpan
                    produk = item.produtu
                    produk.stok_agora += item.kuantidade  
                    produk.save()

                    # ========================================================
                    # 👇 2. CODE ATU RAI OTOMATIS ITEM NE'EBE SOSA ONA IHA MENU STOCK TAMA
                    # ========================================================
                    StockTama.objects.create(
                        produtu=produk,
                        kuantidade=item.kuantidade,
                        katalestu=f"Restock Automatiku via PO No: {po.no_po}",
                        operador=request.user
                    )
                    # ========================================================
                
                if total_akumulasi == 0:
                    po.delete()
                    messages.error(request, 'Atensaun! Favor prense minimu produtu ida.')
                    return render(request, 'formulario/po_form.html', {
                        'form': form,
                        'formset': formset,
                        'title': 'Aumenta Pedidu Sosa nian (Restock)'
                    })
                
                # 3. Update total_folin di PO induk
                po.total_folin = total_akumulasi
                po.save()
                
                # 🚀 OTOMATIS CATAT KE KAS SAI (PENGELUARAN KAS)
                KasSai.objects.create(
                    data_transaksaun=po.data_order,
                    deskrisaun=f"Sosa Stock PO No: {po.no_po}",
                    nominal=po.total_folin,
                    kategoria='Sosa Stock Sasan'
                )
                
                for obj in formset.deleted_objects:
                    obj.delete()
                    
                messages.success(request, 'Purchase Order kria ona, stok aumenta, no Kas Sai rejistu ho susesu!')
                return redirect('po_list')
                
            except Exception as e:
                # 🛡️ PENGAMAN: Jika No. PO kembar, tangkap errornya tanpa bikin halaman merah rusak!
                messages.error(request, f'Atensaun! No. PO "{form.cleaned_data.get("no_po")}" ne\'e tiha ona iha database. Favor uza No. PO seluk.')
        else:
            print("ERROR FORM UTAMA (PO):", form.errors)
            print("ERROR FORMSET ITEM:", formset.errors)
            messages.error(request, 'Atensaun! Favor prense dadus ho loloos.')
            
    else:
        form = PurchaseOrderForm()
        if initial_data:
            formset = DynamicItemFormSet(initial=initial_data)
        else:
            formset = DynamicItemFormSet()
        
    return render(request, 'formulario/po_form.html', {
        'form': form,
        'formset': formset,
        'title': 'Aumenta Pedidu Sosa nian (PO)'
    })


# ==========================================
# 3. EDIT PO & ITEM (EDIT)
# ==========================================
def edit_po(request, pk):
    po = get_object_or_404(PurchaseOrder, pk=pk)
    
    if request.method == 'POST':
        form = PurchaseOrderForm(request.POST, instance=po)
        formset = PurchaseOrderItemFormSet(request.POST, instance=po)
        
        if form.is_valid() and formset.is_valid():
            po = form.save()
            
            items = formset.save(commit=False)
            
            for item in items:
                if not item.produtu or not item.kuantidade:
                    continue
                item.po = po
                item.subtotal = item.kuantidade * item.folin
                item.save()
            
            for obj in formset.deleted_objects:
                obj.delete()
                
            semua_item = po.purchaseorderitem_set.all() 
            po.total_folin = sum(i.subtotal for i in semua_item)
            po.save()
            
            messages.success(request, 'Edit Dadus PO ho Sucessu!')
            return redirect('po_list')
        else:
            print("ERROR EDIT FORM UTAMA:", form.errors)
            print("ERROR EDIT FORMSET ITEM:", formset.errors)
            messages.error(request, 'Atensaun! Failha iha edisaun dadus PO.')
    else:
        form = PurchaseOrderForm(instance=po)
        formset = PurchaseOrderItemFormSet(instance=po)
        
    return render(request, 'formulario/po_form.html', {
        'form': form, 
        'formset': formset,
        'title': 'Edit Purchase Order'
    })

# ==========================================
# 4. HAPUS PO (DELETE)
# ==========================================

def delete_po(request, pk):
    obj = get_object_or_404(PurchaseOrder, pk=pk)
    obj.delete()
    messages.success(request, 'Hamos Dadus PO ho Sucessu!')
    return redirect('po_list') 