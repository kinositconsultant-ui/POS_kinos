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
