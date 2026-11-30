from decimal import Decimal

from django import forms
from django.contrib import messages
from django.db import IntegrityError, transaction
from django.forms import inlineformset_factory
from django.shortcuts import get_object_or_404, redirect, render

from finansas.models import KasSai
from inventory.form import PurchaseOrderForm, PurchaseOrderItemFormSet
from inventory.models import PurchaseOrder, PurchaseOrderItem, StockTama
from produtu.models import Produtu


# ==========================================
# 1. MENAMPILKAN LIST PO (SHOW)
# ==========================================
def show_po(request):
    data = PurchaseOrder.objects.all().order_by("-data_order")
    context = {
        "title": "Lista Purchase Order (PO)",
        "data": data,
    }
    return render(request, "sosa/po_list.html", context)


# ==========================================
# 2. TAMBAH PO & OTOMATIS STOK TAMA + KAS SAI
# ==========================================
def add_po(request):
    product_id = request.GET.get("product")
    product_ids = request.GET.get("products")
    initial_data = []

    if product_ids:
        ids = [i.strip() for i in product_ids.split(",") if i.strip()]
        products = Produtu.objects.filter(id__in=ids)
        for p in products:
            initial_data.append({
                "produtu": p,
                "folin": getattr(p, "folin_sosa", 0),
                "kuantidade": 100,
            })
    elif product_id:
        product_instance = get_object_or_404(Produtu, id=product_id)
        initial_data = [{
            "produtu": product_instance,
            "folin": getattr(product_instance, "folin_sosa", 0),
            "kuantidade": 1,
        }]

    DynamicItemFormSet = inlineformset_factory(
        PurchaseOrder,
        PurchaseOrderItem,
        fields=["produtu", "kuantidade", "folin"],
        extra=len(initial_data) if initial_data else 3,
        widgets={
            "produtu": forms.Select(attrs={"class": "form-control"}),
            "kuantidade": forms.NumberInput(attrs={"class": "form-control", "min": "1"}),
            "folin": forms.NumberInput(attrs={"class": "form-control", "step": "0.01"}),
        },
        can_delete=True,
    )

    if request.method == "POST":
        form = PurchaseOrderForm(request.POST)
        formset = DynamicItemFormSet(request.POST)

        if form.is_valid() and formset.is_valid():
            try:
                with transaction.atomic():
                    # 1. Simpan data induk PO dulu
                    po = form.save(commit=False)
                    po.total_folin = Decimal("0.00")
                    po.save()

                    # 2. Simpan semua item produk yang diinput
                    items = formset.save(commit=False)
                    total_akumulasi = Decimal("0.00")

                    for item in items:
                        if not item.produtu or not item.kuantidade:
                            continue

                        item.po = po
                        item_folin = Decimal(str(item.folin or 0))
                        item.subtotal = Decimal(str(item.kuantidade)) * item_folin
                        item.save()
                        total_akumulasi += item.subtotal

                        # Otomatis tambahkan stok produk saat PO disimpan
                        produk = item.produtu
                        produk.stok_agora = (produk.stok_agora or 0) + int(item.kuantidade)
                        produk.save()

                        # Rai otomatis item ke Stock Tama
                        StockTama.objects.create(
                            produtu=produk,
                            kuantidade=item.kuantidade,
                            katalestu=f"Restock Automatiku via PO No: {po.no_po}",
                            operador=request.user if request.user.is_authenticated else None,
                        )

                    if total_akumulasi <= Decimal("0.00"):
                        raise ValueError("Favor prense minimu produtu ida.")

                    # 3. Update total_folin di PO induk
                    po.total_folin = total_akumulasi
                    po.save()

                    # 4. Otomatis catat ke Kas Sai
                    KasSai.objects.create(
                        data_transaksaun=po.data_order,
                        deskrisaun=f"Sosa Stock PO No: {po.no_po}",
                        nominal=po.total_folin,
                        kategoria="Sosa Stock",
                        no_referensi=po.no_po,
                        dibuat_oleh=request.user if request.user.is_authenticated else None,
                        purchase_order=po,
                    )

                    for obj in formset.deleted_objects:
                        obj.delete()

                messages.success(
                    request, "Purchase Order kria ona, stok aumenta, no Kas Sai rejistu ho susesu!"
                )
                return redirect("po_list")

            except ValueError as ve:
                messages.error(request, f"Atensaun! {str(ve)}")
            except IntegrityError:
                messages.error(
                    request,
                    f'Atensaun! No. PO "{form.cleaned_data.get("no_po")}" ne\'e tiha ona iha database. Favor uza No. PO seluk.',
                )
        else:
            formset_has_errors = any(bool(err) for err in formset.errors) or bool(formset.non_form_errors())
            if form.errors and not formset_has_errors:
                messages.error(
                    request,
                    f'Atensaun! No. PO "{form.cleaned_data.get("no_po", "")}" karik duplikadu ka dadus PO la loos.',
                )
            else:
                messages.error(request, "Atensaun! Favor prense dadus ho loloos.")

    else:
        form = PurchaseOrderForm()
        if initial_data:
            formset = DynamicItemFormSet(initial=initial_data)
        else:
            formset = DynamicItemFormSet()

    return render(
        request,
        "formulario/po_form.html",
        {
            "form": form,
            "formset": formset,
            "title": "Aumenta Pedidu Sosa nian (PO)",
        },
    )


# ==========================================
# 3. EDIT PO & ITEM (EDIT)
# ==========================================
def edit_po(request, pk):
    po = get_object_or_404(PurchaseOrder, pk=pk)

    if request.method == "POST":
        form = PurchaseOrderForm(request.POST, instance=po)
        formset = PurchaseOrderItemFormSet(request.POST, instance=po)

        if form.is_valid() and formset.is_valid():
            with transaction.atomic():
                po = form.save()

                items = formset.save(commit=False)
                for item in items:
                    if not item.produtu or not item.kuantidade:
                        continue
                    item.po = po
                    item.subtotal = Decimal(str(item.kuantidade)) * Decimal(str(item.folin or 0))
                    item.save()

                for obj in formset.deleted_objects:
                    obj.delete()

                semua_item = po.item_po.all()
                po.total_folin = sum((i.subtotal for i in semua_item), Decimal("0.00"))
                po.save()

                KasSai.objects.filter(purchase_order=po).update(
                    data_transaksaun=po.data_order,
                    deskrisaun=f"Sosa Stock PO No: {po.no_po}",
                    nominal=po.total_folin,
                    no_referensi=po.no_po,
                )

            messages.success(request, "Edit Dadus PO ho Sucessu!")
            return redirect("po_list")
        else:
            messages.error(request, "Atensaun! Failha iha edisaun dadus PO.")
    else:
        form = PurchaseOrderForm(instance=po)
        formset = PurchaseOrderItemFormSet(instance=po)

    return render(
        request,
        "formulario/po_form.html",
        {
            "form": form,
            "formset": formset,
            "title": "Edit Purchase Order",
        },
    )


# ==========================================
# 4. HAPUS PO (DELETE)
# ==========================================
def delete_po(request, pk):
    obj = get_object_or_404(PurchaseOrder, pk=pk)
    with transaction.atomic():
        KasSai.objects.filter(purchase_order=obj).delete()
        KasSai.objects.filter(no_referensi=obj.no_po, purchase_order__isnull=True).delete()
        obj.delete()
    messages.success(request, "Hamos Dadus PO ho Sucessu!")
    return redirect("po_list")