from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib import messages
from vendas.models import  *
from vendas.form import *
from produtu.models import *


# ==========================================
# CRUD: MODULU CUSTOMER
# ==========================================
@login_required
@permission_required('vendas.view_customer', raise_exception=True) # <-- GEMBOK LIHAT
def show_customer(request):
    data = Customer.objects.all().order_by('naran')
    return render(request, 'customer/customer_list.html', {'data': data, 'title': 'Dados Customer'})

@login_required
@permission_required('vendas.add_customer', raise_exception=True) # <-- GEMBOK TAMBAH
def add_customer(request):
    if request.method == 'POST':
        form = FormCustomer(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Customer foun kria ona!')
            return redirect('customer_list')
    else:
        form = FormCustomer()
    return render(request, 'formulir/form.html', {'form': form, 'title': 'Aumenta Customer'})

@login_required
@permission_required('vendas.change_customer', raise_exception=True) # <-- GEMBOK EDIT
def edit_customer(request, pk):
    obj = get_object_or_404(Customer, pk=pk)
    if request.method == 'POST':
        form = FormCustomer(request.POST, instance=obj)
        if form.is_valid():
            form.save()
            messages.success(request, 'Customer hadiha ona!')
            return redirect('customer_list')
    else:
        form = FormCustomer(instance=obj)
    return render(request, 'formulir/form.html', {'form': form, 'title': 'Hadiha Customer'})

@login_required
@permission_required('vendas.delete_customer', raise_exception=True) # <-- GEMBOK HAPUS
def delete_customer(request, pk):
    get_object_or_404(Customer, pk=pk).delete()
    messages.success(request, 'Customer hamoos ona!')
    return redirect('customer_list')
