from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from produtu.models import  *
from produtu.form import *
import pandas as pd # <--- Tambahan library untuk Excel


# ==========================================
# CRUD: MODULU MARKA
# ==========================================
def show_marka(request):
    data = Marka.objects.all().order_by('naran')
    return render(request, 'marka/list.html', {'data': data, 'title': 'Dados Marka'})

def add_marka(request):
    if request.method == 'POST':
        form = FormMarka(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Marka foun kria ona!')
            return redirect('marka_list')
    else:
        form = FormMarka()
    return render(request, 'forms/form.html', {'form': form, 'title': 'Aumenta Marka'})

def edit_marka(request, pk):
    obj = get_object_or_404(Marka, pk=pk)
    if request.method == 'POST':
        form = FormMarka(request.POST, instance=obj)
        if form.is_valid():
            form.save()
            messages.success(request, 'Marka hadiha ona!')
            return redirect('marka_list')
    else:
        form = FormMarka(instance=obj)
    return render(request, 'forms/form.html', {'form': form, 'title': 'Hadiha Marka'})

def delete_marka(request, pk):
    get_object_or_404(Marka, pk=pk).delete()
    messages.success(request, 'Marka hamoos ona!')
    return redirect('marka_list')


# ==========================================
# TAMBAHAN: IMPORT EXCEL MARKA
# ==========================================
def import_marka_view(request):
    if request.method == 'POST' and request.FILES.get('excel_file'):
        excel_file = request.FILES['excel_file']
        try:
            df = pd.read_excel(excel_file)
            count = 0
            for _, row in df.iterrows():
                naran = str(row.get('naran', '')).strip()
                deskrisaun = str(row.get('deskrisaun', '')).strip()
                if naran and naran != 'nan':
                    Marka.objects.get_or_create(
                        naran=naran, 
                        defaults={'deskrisaun': deskrisaun if deskrisaun != 'nan' else ''}
                    )
                    count += 1
            messages.success(request, f'Susketsu import marka hamutuk {count} dadus!')
            return redirect('marka_list')
        except Exception as e:
            messages.error(request, f'Sala durante import file: {e}')
            
    context = {'title': 'Import Dados Marka (Excel)'}
    return render(request, 'forms/import_excel.html', context)
