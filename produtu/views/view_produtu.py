from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, permission_required
from produtu.models import Produtu,Marka,Kategoria
from produtu.form import FormProdutu
from django.contrib import messages
from django.http import JsonResponse
import pandas as pd # <---  library import Excel

# ==========================================
# KODIGU FOUN PRODUTU
# ==========================================
def show_produtu(request):
    obj = Produtu.objects.filter(is_active=True).order_by('-id')
    context = {
        'title': 'Produtu',
        'data': obj
    }
    return render(request, 'produtu/list.html', context)
    

@login_required
@permission_required('produtu.add_produtu', raise_exception=True)
def add_produtu(request):
    if request.method == "POST":
        form = FormProdutu(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Aumenta dadus ho susesu!')
            return redirect('produtu_list')
    else:
        form = FormProdutu()
    
    #  FOTI DADUS KATEGORIA DATABASE
    kategorias = Kategoria.objects.all()
    
    context = {
        'title': 'Add Produtu',
        'form': form,
        'btn': 'Save',
        'kategorias': kategorias,  
    }
    return render(request, 'forms/form_produtu.html', context)

def update_produtu(request, pk):
    obj = get_object_or_404(Produtu, pk=pk)
    if request.method == "POST":
        # TAMBAHKAN request.FILES di sini agar update foto produk berfungsi normal
        form = FormProdutu(request.POST, request.FILES, instance=obj)
        if form.is_valid():
            form.save()
            messages.success(request, 'Atualiza dadus ho susesu!')
            return redirect('produtu_list')
    else:
        form = FormProdutu(instance=obj)
    
    context = {
        'title': 'Update Produtu',
        'form': form,
        'btn': 'Update'
    }
    return render(request, 'forms/form_produtu.html', context)

@login_required
@permission_required('produtu.delete_produtu', raise_exception=True)
def delete_produtu(request, pk):
    obj = get_object_or_404(Produtu, pk=pk)
    obj.is_active = False  # Mengubah status produk jadi tidak aktif
    obj.save()             # <-- GUNAKAN SAVE, BUKAN DELETE!
    messages.success(request, 'Produtu susesu deaktiva!')
    return redirect('produtu_list')



# # ==========================================
# # AUMENTA: IMPORT EXCEL PRODUTU
# # ==========================================
# @login_required
# def import_produtu_view(request):
#     if request.method == 'POST':
#         excel_file = request.FILES.get('excel_file')
#         if not excel_file:
#             messages.error(request, 'Favor hatama file Excel uluk!')
#             return redirect('import_produtu')

#         try:
#             df = pd.read_excel(excel_file)
#             count = 0
#             for _, row in df.iterrows():
#                 # 1. Ambil dan bersihkan nama produk
#                 naran = str(row.get('naran', '')).strip()
#                 if not naran or naran == 'nan':
#                     continue
                
#                 # 2. Tangani Kategori (Hanya mencari yang sudah ada, TIDAK membuat baru)
#                 kategori_obj = None
#                 kat_name = str(row.get('kategoria', '')).strip()
#                 if kat_name and kat_name != 'nan':
#                     kategori_obj = Kategoria.objects.filter(naran__iexact=kat_name).first()

#                 # 3. Tangani Marka (Hanya mencari yang sudah ada, TIDAK membuat baru)
#                 marka_obj = None
#                 marka_name = str(row.get('marka', '')).strip()
#                 if marka_name and marka_name != 'nan':
#                     marka_obj = Marka.objects.filter(naran__iexact=marka_name).first()

#                 # 4. Tangani Barcode
#                 barcode = str(row.get('barcode', '')).strip()
#                 if not barcode or barcode == 'nan' or barcode.lower() == 'none':
#                     barcode = None

#                 # 5. Konversi Angka dengan Aman
#                 try:
#                     folin_sosa = float(row.get('folin_sosa', 0))
#                 except (ValueError, TypeError):
#                     folin_sosa = 0.0

#                 try:
#                     stok_agora = int(row.get('stok_agora', 0))
#                 except (ValueError, TypeError):
#                     stok_agora = 0

#                 try:
#                     stok_minimum = int(row.get('stok_minimum', 20))
#                 except (ValueError, TypeError):
#                     stok_minimum = 20

#                 # 6. Hitung Otomatis Folin Fa'an Berdasarkan Persen Margin Kategoria
#                 persen_margin = float(kategori_obj.persen_margin) if (kategori_obj and hasattr(kategori_obj, 'persen_margin')) else 20.0
#                 folin_faan = folin_sosa + (folin_sosa * persen_margin / 100)

#                 # 7. Simpan atau Update Produk ke Database
#                 Produtu.objects.update_or_create(
#                     naran=naran,
#                     defaults={
#                         'kategoria': kategori_obj,
#                         'marka': marka_obj,
#                         'barcode': barcode,
#                         'folin_sosa': folin_sosa,
#                         'folin_faan': folin_faan,
#                         'stok_agora': stok_agora,
#                         'stok_minimum': stok_minimum,
#                         'is_active': True,
#                     }
#                 )
#                 count += 1
                
#             messages.success(request, f'Susketsu import produtu hamutuk {count} dadus ho susesu!')
#             return redirect('produtu_list')
#         except Exception as e:
#             print("--- ERROR DETAIL IMPORT PRODUTU ---:", str(e))
#             messages.error(request, f'Sala durante import file: {e}')
            
#     context = {'title': 'Import Dados Produtu (Excel)'}
#     return render(request, 'forms/import_excel.html', context)
