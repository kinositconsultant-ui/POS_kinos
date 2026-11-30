from django.shortcuts import get_object_or_404, render

from inventory.models import PurchaseOrder

# ... fungsi view lainnya (seperti po_list) ...

def po_detail(request, id):
    # Mengambil data PO berdasarkan ID
    po = get_object_or_404(PurchaseOrder, id=id) 
    
    context = {
        'title': f'Detail PO: {po.no_po}',
        'po': po,
    }
    # Pastikan file html ini nanti kamu buat di templates/pembelian/
    return render(request, 'sosa/po_detail.html', context)