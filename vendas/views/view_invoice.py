from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
# from django.contrib import messages
from vendas.models import *
from vendas.form import *  
from produtu.form import *  

def invoice_list(request):
    invoices = Invoice.objects.all()
    return render(request, 'invoice/invoice_list.html', {'invoices': invoices})

@login_required
def invoice_detail(request, pk):
    """ Fungsi untuk memanggil dan menampilkan halaman nota belanjaan """
    invoice = get_object_or_404(Invoice, pk=pk)
    context = {
        'title': f'Detail Invoice {invoice.no_invoice}',
        'invoice': invoice,
    }
    return render(request, 'invoice/invoice_detail.html', context)
