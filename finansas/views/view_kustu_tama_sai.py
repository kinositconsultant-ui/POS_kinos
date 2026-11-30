import csv
from decimal import Decimal

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Q, Sum
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.dateparse import parse_date

from finansas.form import FormKasTama, KasSaiForm
from finansas.models import KasSai, KasTama
from inventory.models import PurchaseOrder


def _filter_kas_querysets(request):
    """Menyaring queryset KasTama dan KasSai berdasarkan parameter GET aktif."""
    q = (request.GET.get("q") or "").strip()
    dari_str = (request.GET.get("dari") or "").strip()
    sampai_str = (request.GET.get("sampai") or "").strip()
    sumber_filter = (request.GET.get("sumber") or "").strip()
    kategoria_filter = (request.GET.get("kategoria") or "").strip()

    dari_date = parse_date(dari_str) if dari_str else None
    sampai_date = parse_date(sampai_str) if sampai_str else None

    qs_tama = KasTama.objects.select_related("dibuat_oleh").all()
    qs_sai = KasSai.objects.select_related("dibuat_oleh", "purchase_order").all()

    if q:
        search_filter = (
            Q(deskrisaun__icontains=q)
            | Q(no_referensi__icontains=q)
            | Q(dibuat_oleh__username__icontains=q)
            | Q(dibuat_oleh__first_name__icontains=q)
            | Q(dibuat_oleh__last_name__icontains=q)
        )
        qs_tama = qs_tama.filter(search_filter)
        qs_sai = qs_sai.filter(search_filter)

    if dari_date:
        qs_tama = qs_tama.filter(data_transaksaun__gte=dari_date)
        qs_sai = qs_sai.filter(data_transaksaun__gte=dari_date)

    if sampai_date:
        qs_tama = qs_tama.filter(data_transaksaun__lte=sampai_date)
        qs_sai = qs_sai.filter(data_transaksaun__lte=sampai_date)

    if sumber_filter in {"OTOMATIS", "MANUAL"}:
        qs_tama = qs_tama.filter(sumber=sumber_filter)

    if kategoria_filter:
        qs_sai = qs_sai.filter(kategoria=kategoria_filter)

    return {
        "qs_tama": qs_tama,
        "qs_sai": qs_sai,
        "q": q,
        "dari": dari_str,
        "sampai": sampai_str,
        "sumber": sumber_filter,
        "kategoria": kategoria_filter,
    }


@login_required
def kustu_tama_sai_list(request):
    """Menampilkan ringkasan, filter, dan form tambah/hapus Kas Tama serta Kas Sai."""
    form_tama = FormKasTama()
    form_sai = KasSaiForm()

    if request.method == "POST":
        if "submit_tama" in request.POST:
            form_tama = FormKasTama(request.POST)
            if form_tama.is_valid():
                kas = form_tama.save(commit=False)
                kas.sumber = "MANUAL"
                kas.dibuat_oleh = request.user
                kas.save()
                messages.success(request, "Dadus Kas Tama rai ona ho susesu.")
                return redirect("finansas:kustu_tama_sai_list")
            messages.error(request, "Favor verifika dadus Kas Tama ne'ebé hatama.")

        elif "submit_sai" in request.POST:
            form_sai = KasSaiForm(request.POST)
            if form_sai.is_valid():
                kas = form_sai.save(commit=False)
                kas.dibuat_oleh = request.user
                kas.save()
                messages.success(request, "Dadus Kas Sai rai ona ho susesu.")
                return redirect("finansas:kustu_tama_sai_list")
            messages.error(request, "Favor verifika dadus Kas Sai ne'ebé hatama.")

        elif "delete_tama_id" in request.POST:
            tama_obj = get_object_or_404(KasTama, pk=request.POST.get("delete_tama_id"))
            if tama_obj.sumber == "OTOMATIS":
                messages.warning(
                    request, "Kas Tama husi vendasun automátiku labele hamoos direitamente."
                )
            else:
                tama_obj.delete()
                messages.success(request, "Hamos kustu tama ho sussesu.")
            return redirect("finansas:kustu_tama_sai_list")

        elif "delete_sai_id" in request.POST:
            sai_obj = get_object_or_404(KasSai, pk=request.POST.get("delete_sai_id"))
            with transaction.atomic():
                po_terkait = sai_obj.purchase_order
                if not po_terkait and sai_obj.no_referensi:
                    po_terkait = PurchaseOrder.objects.filter(no_po=sai_obj.no_referensi).first()
                sai_obj.delete()
                if po_terkait:
                    po_terkait.delete()
            messages.success(request, "Hamos kustu sai ho sussesu.")
            return redirect("finansas:kustu_tama_sai_list")

    filtered = _filter_kas_querysets(request)
    qs_tama = filtered["qs_tama"]
    qs_sai = filtered["qs_sai"]

    total_tama = qs_tama.aggregate(total=Sum("nominal"))["total"] or Decimal("0.00")
    total_sai = qs_sai.aggregate(total=Sum("nominal"))["total"] or Decimal("0.00")
    saldo_kas = total_tama - total_sai

    rekap_kategori = (
        qs_sai.values("kategoria")
        .annotate(total=Sum("nominal"))
        .order_by("-total")
    )

    context = {
        "title": "Kustu Tama & Sai",
        "data_tama": qs_tama,
        "data_sai": qs_sai,
        "form_tama": form_tama,
        "form_sai": form_sai,
        "total_tama": total_tama,
        "total_sai": total_sai,
        "saldo_kas": saldo_kas,
        "rekap_kategori": rekap_kategori,
        "q": filtered["q"],
        "dari": filtered["dari"],
        "sampai": filtered["sampai"],
        "selected_sumber": filtered["sumber"],
        "selected_kategoria": filtered["kategoria"],
        "kategoria_choices": KasSai.KATEGORI_CHOICES,
    }
    return render(request, "kas_tama_sai/kustu_tama_sai.html", context)


@login_required
def export_kustu_tama_sai_csv(request):
    """Mengekspor data Kas Tama dan Kas Sai yang terfilter ke file CSV."""
    filtered = _filter_kas_querysets(request)
    qs_tama = filtered["qs_tama"]
    qs_sai = filtered["qs_sai"]

    timestamp = timezone.localtime().strftime("%Y%m%d_%H%M")
    response = HttpResponse(content_type="text/csv; charset=utf-8-sig")
    response["Content-Disposition"] = f'attachment; filename="relatoriu_finansas_{timestamp}.csv"'

    writer = csv.writer(response)
    writer.writerow([
        "Tipu",
        "Data Transaksaun",
        "Deskrisaun",
        "Kategoria / Fonte",
        "Métodu Pagamentu",
        "Nú. Referénsia",
        "Nominál ($)",
        "Utilizadór",
    ])

    total_tama = Decimal("0.00")
    for t in qs_tama:
        nominal_val = t.nominal or Decimal("0.00")
        total_tama += nominal_val
        user_label = (
            (t.dibuat_oleh.get_full_name() or t.dibuat_oleh.username)
            if t.dibuat_oleh
            else "-"
        )
        writer.writerow([
            "KAS TAMA",
            t.data_transaksaun.strftime("%Y-%m-%d"),
            t.deskrisaun,
            t.get_sumber_display(),
            t.get_metode_pembayaran_display(),
            t.no_referensi or "-",
            f"{nominal_val:.2f}",
            user_label,
        ])

    total_sai = Decimal("0.00")
    for s in qs_sai:
        nominal_val = s.nominal or Decimal("0.00")
        total_sai += nominal_val
        user_label = (
            (s.dibuat_oleh.get_full_name() or s.dibuat_oleh.username)
            if s.dibuat_oleh
            else "-"
        )
        writer.writerow([
            "KAS SAI",
            s.data_transaksaun.strftime("%Y-%m-%d"),
            s.deskrisaun,
            s.kategoria,
            s.get_metode_pembayaran_display(),
            s.no_referensi or "-",
            f"{nominal_val:.2f}",
            user_label,
        ])

    writer.writerow([])
    writer.writerow(["TOTÁL KAS TAMA", "", "", "", "", "", f"{total_tama:.2f}", ""])
    writer.writerow(["TOTÁL KAS SAI", "", "", "", "", "", f"{total_sai:.2f}", ""])
    writer.writerow(["SALDO LÍQUIDU", "", "", "", "", "", f"{(total_tama - total_sai):.2f}", ""])

    return response