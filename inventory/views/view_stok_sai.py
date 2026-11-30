from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import DatabaseError, transaction
from django.db.models import Sum
from django.shortcuts import get_object_or_404, redirect, render

from inventory.models import StockSai
from produtu.models import Produtu


@login_required
def stock_sai_list(request):
    list_sai = StockSai.objects.select_related('produtu', 'operador').all().order_by('-data_sai')
    produtus = Produtu.objects.filter(is_active=True).order_by('naran')

    # Ringkasan Statistik
    total_transaksi = list_sai.count()
    total_qty_sai = list_sai.aggregate(total=Sum('kuantidade'))['total'] or 0

    if request.method == "POST":
        produtu_id = request.POST.get('produtu')
        try:
            qty = int(request.POST.get('kuantidade', 0))
        except (ValueError, TypeError):
            qty = 0
            
        ket = request.POST.get('katalestu', '').strip()

        if not produtu_id or qty <= 0:
            messages.error(request, "Atensaun! Favor hili produtu no hatama kuantidade ne'ebe loloos.")
            return redirect('stock_sai_list')

        produtu = get_object_or_404(Produtu, id=produtu_id)

        if produtu.stok_agora < qty:
            messages.error(request, f"Erro! Stok atual deit {produtu.stok_agora}, labele hasai {qty} pcs.")
            return redirect('stock_sai_list')

        try:
            with transaction.atomic():
                StockSai.objects.create(
                    produtu=produtu,
                    kuantidade=qty,
                    katalestu=ket,
                    operador=request.user
                )
                # Mengurangi stok produk saat ini
                produtu.stok_agora -= qty
                produtu.save()

            messages.success(request, f"Susesu hasai stok (-{qty}) ba produtu: {produtu.naran}")
        except (DatabaseError, ValueError, TypeError) as e:
            messages.error(request, f"Sala wainhira rai stock sai: {e}")
            
        return redirect('stock_sai_list')

    return render(request, 'operasional/stock_sai.html', {
        'list_sai': list_sai,
        'produtus': produtus,
        'total_transaksi': total_transaksi,
        'total_qty_sai': total_qty_sai,
    })