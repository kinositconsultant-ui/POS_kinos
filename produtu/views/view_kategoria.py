from django.shortcuts import render, redirect, get_object_or_404
from produtu.models import *
from produtu.form import *
from django.contrib import messages
import pandas as pd # <--- Tambahan library untuk Excel

# Create your views here.
def show_ktg(request):
  obj = Kategoria.objects.all()
  context = {
    'title':'Kategoria',
    'data': obj
  }
  
  return render(request, 'ktg/list.html', context)

def add_ktg(request):
  if request.method == "POST":
    form = FormKtg(request.POST)
    if form.is_valid():
      form.save()
      messages.success(request, 'Aumenta dadu ho susesu!')
      return redirect('ktg_list')
  else:
    form = FormKtg()
  context = {
    'title':'Add Kategoraia',
    'form':form,
    'btn':'Save'
  }
  
  return  render(request, 'forms/form.html', context)

def update_ktg(request, pk):
  obj = get_object_or_404(Kategoria, pk=pk)
  if request.method == "POST":
    form = FormKtg(request.POST, instance=obj)
    if form.is_valid():
      form.save()
      messages.success(request, 'Aumenta dadus ho susesu!')
      return redirect('ktg_list')
  else:
    form = FormKtg(instance=obj)
  context = {
    'title':'Update Kategoraia',
    'form':form,
    'btn':'Update'
  }
  
  return  render(request, 'forms/form.html', context)

def delete_ktg(request, pk):
  obj = get_object_or_404(Kategoria, pk=pk)
  messages.success(request, 'Kategoria hamoos ona!')
  obj.delete()
  
  return redirect('ktg_list')


# ==========================================
# TAMBAHAN: IMPORT EXCEL KATEGORIA
# ==========================================
def import_kategori_view(request):
    if request.method == 'POST' and request.FILES.get('excel_file'):
        excel_file = request.FILES['excel_file']
        try:
            df = pd.read_excel(excel_file)
            count = 0
            for _, row in df.iterrows():
                naran = str(row.get('naran', '')).strip()
                deskrisaun = str(row.get('deskrisaun', '')).strip()
                persen_margin = row.get('persen_margin', 20.00)
                
                if naran and naran != 'nan':
                    Kategoria.objects.get_or_create(
                        naran=naran,
                        defaults={
                            'deskrisaun': deskrisaun if deskrisaun != 'nan' else '',
                            'persen_margin': persen_margin if pd.notna(persen_margin) else 20.00
                        }
                    )
                    count += 1
            messages.success(request, f'Susketsu import kategoria hamutuk {count} dadus!')
            return redirect('ktg_list')
        except Exception as e:
            messages.error(request, f'Sala durante import file: {e}')
            
    context = {'title': 'Import Dados Kategoria (Excel)'}
    return render(request, 'forms/import_excel.html', context)
