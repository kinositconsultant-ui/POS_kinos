from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from inventory.form import *
from inventory.models import *
from produtu.models import *


# ==========================================
# CRUD: MODULU FORNESEDOR
# ==========================================
def show_fornesedor(request):
    data = Fornesedor.objects.all().order_by('naran')
    return render(request, 'fornesedor/fornesedor_list.html', {'data': data, 'title': 'Dados Fornesedor'})

def add_fornesedor(request):
    if request.method == 'POST':
        form = FormFornesedor(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Fornesedor foun kria ona!')
            return redirect('fornesedor_list')
    else:
        form = FormFornesedor()
    return render(request, 'formulario/form.html', {'form': form, 'title': 'Aumenta Fornesedor'})

def edit_fornesedor(request, pk):
    obj = get_object_or_404(Fornesedor, pk=pk)
    if request.method == 'POST':
        form = FormFornesedor(request.POST, instance=obj)
        if form.is_valid():
            form.save()
            messages.success(request, 'Fornesedor hadia ona!')
            return redirect('fornesedor_list')
    else:
        form = FormFornesedor(instance=obj)
    return render(request, 'formulario/form.html', {'form': form, 'title': 'Hadia Fornesedor'})

def delete_fornesedor(request, pk):
    get_object_or_404(Fornesedor, pk=pk).delete()
    messages.success(request, 'Fornesedor hamoos ona!')
    return redirect('fornesedor_list')