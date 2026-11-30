# import datetime
from decimal import Decimal

import openpyxl
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Sum
from django.http import HttpResponse
from django.shortcuts import render
from django.utils.dateparse import parse_date
from django.utils.timezone import localtime, now
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from finansas.models import KasSai
from inventory.models import PurchaseOrder
from produtu.models import Produtu
from vendas.models import Penjualan, PenjualanItem


def _get_po_supplier_name(po):
    """Ambil nama supplier/fornesedor secara aman tanpa memicu error lookup."""
    for attr in ("fornesedor", "fornesedór", "supplier", "fornecedor", "naran_fornesedor"):
        if hasattr(po, attr):
            val = getattr(po, attr)
            if val:
                return str(val)
    return "-"


def _build_excel_response(filename, title, subtitle, headers, rows, total_row=None, currency_cols=None):
    """Helper untuk membuat file Excel (.xlsx) rapi dengan styling profesional."""
    currency_cols = set(currency_cols or [])
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Relatoriu"

    # Styling
    title_font = Font(name="Calibri", size=14, bold=True, color="0F172A")
    sub_font = Font(name="Calibri", size=10, italic=True, color="475569")
    header_fill = PatternFill(start_color="0F172A", end_color="0F172A", fill_type="solid")
    header_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    total_fill = PatternFill(start_color="E2E8F0", end_color="E2E8F0", fill_type="solid")
    total_font = Font(name="Calibri", size=10, bold=True, color="0F172A")
    zebra_fill = PatternFill(start_color="F8FAFC", end_color="F8FAFC", fill_type="solid")

    thin_side = Side(border_style="thin", color="CBD5E1")
    border_all = Border(left=thin_side, right=thin_side, top=thin_side, bottom=thin_side)

    # Judul & Subjudul
    ws["A1"] = title
    ws["A1"].font = title_font
    ws["A2"] = subtitle
    ws["A2"].font = sub_font

    start_row = 4
    # Header
    for col_idx, h in enumerate(headers, start=1):
        cell = ws.cell(row=start_row, column=col_idx, value=h)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = border_all
    ws.row_dimensions[start_row].height = 24

    # Data Rows
    for r_idx, row_vals in enumerate(rows, start=start_row + 1):
        for c_idx, val in enumerate(row_vals, start=1):
            cell = ws.cell(row=r_idx, column=c_idx, value=val)
            cell.border = border_all
            if r_idx % 2 == 1:
                cell.fill = zebra_fill
            if c_idx in currency_cols and isinstance(val, (int, float, Decimal)):
                cell.number_format = '"$"#,##0.00'
                cell.alignment = Alignment(horizontal="right", vertical="center")
            elif isinstance(val, (int, float, Decimal)):
                cell.alignment = Alignment(horizontal="right", vertical="center")
            else:
                cell.alignment = Alignment(horizontal="left", vertical="center")

    # Total Row
    if total_row:
        t_row_idx = start_row + len(rows) + 1
        for c_idx, val in enumerate(total_row, start=1):
            cell = ws.cell(row=t_row_idx, column=c_idx, value=val)
            cell.fill = total_fill
            cell.font = total_font
            cell.border = border_all
            if c_idx in currency_cols and isinstance(val, (int, float, Decimal)):
                cell.number_format = '"$"#,##0.00'
                cell.alignment = Alignment(horizontal="right", vertical="center")
            elif isinstance(val, (int, float, Decimal)):
                cell.alignment = Alignment(horizontal="right", vertical="center")

    # Auto-fit Lebar Kolom
    # Auto-fit Lebar Kolom
    for col_idx in range(1, len(headers) + 1):
        col_letter = get_column_letter(col_idx)
        max_len = max(
            [len(str(headers[col_idx - 1]))]
            + [len(str(row_vals[col_idx - 1] or "")) for row_vals in rows]
        )
        ws.column_dimensions[col_letter].width = min(max_len + 5, 42)

    ws.freeze_panes = f"A{start_row + 1}"

    response = HttpResponse(
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    response["Content-Disposition"] = f'attachment; filename="{filename}"'
    wb.save(response)
    return response


# ==========================================
# 1. RELATORIO VENDAS (PENJUALAN)
# ==========================================
@login_required
def report_vendas(request):
    dari = (request.GET.get("dari") or "").strip()
    sampai = (request.GET.get("sampai") or "").strip()

    data = Penjualan.objects.select_related("customer", "user").all().order_by("-data_penjualan")
    if dari and parse_date(dari):
        data = data.filter(data_penjualan__date__gte=parse_date(dari))
    if sampai and parse_date(sampai):
        data = data.filter(data_penjualan__date__lte=parse_date(sampai))

    total_penjualan = data.aggregate(total=Sum("total_folin"))["total"] or Decimal("0.00")

    if request.GET.get("export") == "excel":
        headers = ["Nú.", "Data", "Nú. Nota", "Kliente", "Métodu", "Kasir", "Totál ($)"]
        rows = []
        for idx, item in enumerate(data, start=1):
            rows.append([
                idx,
                item.data_penjualan.strftime("%d/%m/%Y %H:%M") if item.data_penjualan else "-",
                item.no_penjualan,
                str(item.customer) if item.customer else "Kliente Jerál",
                item.metode_pagamentu,
                item.user.username if item.user else "-",
                float(item.total_folin or 0),
            ])
        return _build_excel_response(
            filename=f"relatorio_vendas_{localtime().strftime('%Y%m%d')}.xlsx",
            title="RELATÓRIU VENDASUN (POS)",
            subtitle=f"Períodu: {dari or 'Hotu-hotu'} to'o {sampai or 'Ohin'} | Imprime: {localtime().strftime('%d/%m/%Y %H:%M')}",
            headers=headers,
            rows=rows,
            total_row=["", "", "", "", "", "TOTÁL VENDASUN", float(total_penjualan)],
            currency_cols=[7],
        )

    context = {
        "title": "Relatóriu Vendasun (Report Faan)",
        "data": data,
        "total_penjualan": total_penjualan,
        "dari": dari,
        "sampai": sampai,
        "printed_at": localtime(),
    }
    return render(request, "report/report_vendas.html", context)


# ==========================================
# 2. RELATORIO SOSA (PURCHASE ORDER)
# ==========================================
@login_required
def report_sosa(request):
    dari = (request.GET.get("dari") or "").strip()
    sampai = (request.GET.get("sampai") or "").strip()

    po_fields = {f.name for f in PurchaseOrder._meta.get_fields()}
    rel_fields = [f for f in ("fornesedor", "supplier") if f in po_fields]

    qs = PurchaseOrder.objects.select_related(*rel_fields) if rel_fields else PurchaseOrder.objects.all()
    qs = qs.order_by("-data_order")

    if dari and parse_date(dari):
        qs = qs.filter(data_order__gte=parse_date(dari))
    if sampai and parse_date(sampai):
        qs = qs.filter(data_order__lte=parse_date(sampai))

    total_pembelian = qs.aggregate(total=Sum("total_folin"))["total"] or Decimal("0.00")
    data = list(qs)
    for item in data:
        item.nama_fornesedor = _get_po_supplier_name(item)

    if request.GET.get("export") == "excel":
        headers = ["Nú.", "Data Order", "Nú. PO / Referénsia", "Fornesedór", "Status", "Totál ($)"]
        rows = []
        for idx, item in enumerate(data, start=1):
            rows.append([
                idx,
                item.data_order.strftime("%d/%m/%Y") if item.data_order else "-",
                getattr(item, "no_po", None) or getattr(item, "kode_po", None) or f"PO-{item.id}",
                item.nama_fornesedor,
                getattr(item, "status", "-"),
                float(item.total_folin or 0),
            ])
        return _build_excel_response(
            filename=f"relatorio_sosa_{localtime().strftime('%Y%m%d')}.xlsx",
            title="RELATÓRIU SOSA SASÁN (PURCHASE ORDER)",
            subtitle=f"Períodu: {dari or 'Hotu-hotu'} to'o {sampai or 'Ohin'} | Imprime: {localtime().strftime('%d/%m/%Y %H:%M')}",
            headers=headers,
            rows=rows,
            total_row=["", "", "", "", "TOTÁL SOSA", float(total_pembelian)],
            currency_cols=[6],
        )

    context = {
        "title": "Relatóriu Sosa (Report Sosa / PO)",
        "data": data,
        "total_pembelian": total_pembelian,
        "dari": dari,
        "sampai": sampai,
        "printed_at": localtime(),
    }
    return render(request, "report/report_sosa.html", context)


# ==========================================
# 3. RELATORIO INVENTORY (STOK BARANG)
# ==========================================
@login_required
def report_inventory(request):
    status_filter = (request.GET.get("status") or "").strip()
    data = Produtu.objects.all().order_by("naran")

    if status_filter == "low":
        data = data.filter(stok_agora__gt=0, stok_agora__lte=5)
    elif status_filter == "empty":
        data = data.filter(stok_agora__lte=0)

    total_stok = data.aggregate(total=Sum("stok_agora"))["total"] or 0
    total_nilai_aset = sum(
        (Decimal(str(p.stok_agora or 0)) * Decimal(str(p.folin_sosa or 0))) for p in data
    )

    if request.GET.get("export") == "excel":
        headers = ["Nú.", "Naran Produtu", "Folin Sosa ($)", "Folin Faan ($)", "Stok Agora", "Valór Aset ($)"]
        rows = []
        for idx, p in enumerate(data, start=1):
            stok = p.stok_agora or 0
            f_sosa = Decimal(str(p.folin_sosa or 0))
            f_faan = Decimal(str(getattr(p, "folin_faan", 0) or 0))
            rows.append([
                idx,
                p.naran,
                float(f_sosa),
                float(f_faan),
                stok,
                float(stok * f_sosa),
            ])
        return _build_excel_response(
            filename=f"relatorio_inventory_{localtime().strftime('%Y%m%d')}.xlsx",
            title="RELATÓRIU INVENTÁRIU (STOK SASÁN)",
            subtitle=f"Imprime: {localtime().strftime('%d/%m/%Y %H:%M')}",
            headers=headers,
            rows=rows,
            total_row=["", "TOTÁL", "", "", total_stok, float(total_nilai_aset)],
            currency_cols=[3, 4, 6],
        )

    context = {
        "title": "Relatóriu Inventáriu (Report Stock-Sasán)",
        "data": data,
        "total_stok": total_stok,
        "total_nilai_aset": total_nilai_aset,
        "status_filter": status_filter,
        "printed_at": localtime(),
    }
    return render(request, "report/report_inventory.html", context)


# ==========================================
# 4. RELATORIO PROFIT (KEUNTUNGAN REAL)
# ==========================================
@login_required
def report_profit(request):
    current_date = now()
    selected_bulan = request.GET.get("bulan", str(current_date.month))
    selected_tahun = request.GET.get("tahun", str(current_date.year))

    penjualan_list = Penjualan.objects.all()
    if selected_bulan and selected_tahun:
        penjualan_list = penjualan_list.filter(
            data_penjualan__month=selected_bulan,
            data_penjualan__year=selected_tahun,
        )

    item_penjualan = PenjualanItem.objects.select_related("produtu").filter(penjualan__in=penjualan_list)

    total_pendapatan = penjualan_list.aggregate(total=Sum("total_folin"))["total"] or Decimal("0.00")
    total_modal_barang = Decimal("0.00")
    rekap_produk = {}

    for item in item_penjualan:
        prod = item.produtu
        if not prod:
            continue

        qty = item.kuantidade or 0
        harga_jual = item.folin_faan if hasattr(item, "folin_faan") else (item.subtotal / qty if qty > 0 else Decimal("0.00"))
        subtotal_jual = Decimal(str(item.subtotal or 0))

        modal_satuan = Decimal(str(prod.folin_sosa or 0))
        subtotal_modal = qty * modal_satuan
        total_modal_barang += subtotal_modal

        prod_id = prod.id
        if prod_id not in rekap_produk:
            rekap_produk[prod_id] = {
                "naran": prod.naran,
                "folin_sosa": modal_satuan,
                "folin_faan": harga_jual,
                "terjual": 0,
                "total_penjualan": Decimal("0.00"),
                "total_modal": Decimal("0.00"),
                "profit": Decimal("0.00"),
            }

        rekap_produk[prod_id]["terjual"] += qty
        rekap_produk[prod_id]["total_penjualan"] += subtotal_jual
        rekap_produk[prod_id]["total_modal"] += subtotal_modal
        rekap_produk[prod_id]["profit"] = (
            rekap_produk[prod_id]["total_penjualan"] - rekap_produk[prod_id]["total_modal"]
        )

    kas_sai_list = KasSai.objects.all()
    if selected_bulan and selected_tahun:
        kas_sai_list = kas_sai_list.filter(
            data_transaksaun__month=selected_bulan,
            data_transaksaun__year=selected_tahun,
        )

    total_operasional_gaji = (
        kas_sai_list.exclude(kategoria="Sosa Stock").aggregate(total=Sum("nominal"))["total"]
        or Decimal("0.00")
    )
    gross_profit = total_pendapatan - total_modal_barang
    net_profit = gross_profit - total_operasional_gaji
    produk_profit_list = list(rekap_produk.values())

    bulan_choices = [
        ("1", "Janeiru"), ("2", "Fevereiru"), ("3", "Marsu"), ("4", "Abril"),
        ("5", "Maiu"), ("6", "Junhu"), ("7", "Julhu"), ("8", "Agustu"),
        ("9", "Setembru"), ("10", "Outubru"), ("11", "Novembru"), ("12", "Dezembru"),
    ]
    bulan_dict = dict(bulan_choices)
    nama_bulan = bulan_dict.get(str(selected_bulan), selected_bulan)
    tahun_choices = [str(current_date.year), str(current_date.year - 1), str(current_date.year - 2)]

    if request.GET.get("export") == "excel":
        headers = [
            "Nú.",
            "Naran Produtu",
            "Folin Sosa ($)",
            "Folin Faan ($)",
            "Qty Fa'an",
            "Totál Vendasun ($)",
            "Totál Modál ($)",
            "Lukru Brutu ($)",
        ]
        rows = []
        for idx, p in enumerate(produk_profit_list, start=1):
            rows.append([
                idx,
                p["naran"],
                float(p["folin_sosa"]),
                float(p["folin_faan"]),
                p["terjual"],
                float(p["total_penjualan"]),
                float(p["total_modal"]),
                float(p["profit"]),
            ])
        rows.append([])
        rows.append(["", "TOTÁL PENDAPATAN", "", "", "", float(total_pendapatan), "", ""])
        rows.append(["", "TOTÁL MODÁL (HPP)", "", "", "", "", float(total_modal_barang), ""])
        rows.append(["", "KUSTU OPERASIONAL & SALÁRIU", "", "", "", "", float(total_operasional_gaji), ""])
        rows.append(["", "NET PROFIT (LUKRU LÍQUIDU)", "", "", "", "", "", float(net_profit)])

        return _build_excel_response(
            filename=f"relatorio_profit_{nama_bulan}_{selected_tahun}.xlsx",
            title=f"RELATÓRIU PROFIT FINANSEIRU ({nama_bulan.upper()} {selected_tahun})",
            subtitle=f"Imprime: {localtime().strftime('%d/%m/%Y %H:%M')}",
            headers=headers,
            rows=rows,
            currency_cols=[3, 4, 6, 7, 8],
        )

    context = {
        "title": "Relatóriu Profit (Report Finanseiru Reál)",
        "produk_profit_list": produk_profit_list,
        "total_pendapatan": total_pendapatan,
        "total_modal": total_modal_barang,
        "gross_profit": gross_profit,
        "total_pengeluaran": total_operasional_gaji,
        "net_profit": net_profit,
        "selected_bulan": str(selected_bulan),
        "selected_tahun": str(selected_tahun),
        "nama_bulan": nama_bulan,
        "bulan_choices": bulan_choices,
        "tahun_choices": tahun_choices,
        "printed_at": localtime(),
    }
    return render(request, "report/report_profit.html", context)


# ==========================================
# 5. RELATORIO KASIR
# ==========================================
@login_required
def report_kasir(request):
    dari = (request.GET.get("dari") or "").strip()
    sampai = (request.GET.get("sampai") or "").strip()

    qs = Penjualan.objects.all()
    if dari and parse_date(dari):
        qs = qs.filter(data_penjualan__date__gte=parse_date(dari))
    if sampai and parse_date(sampai):
        qs = qs.filter(data_penjualan__date__lte=parse_date(sampai))

    rekap_kasir = (
        qs.values("user__username", "user__first_name", "user__last_name")
        .annotate(
            total_transaksi=Count("id"),
            total_penjualan=Sum("total_folin"),
        )
        .order_by("-total_penjualan")
    )

    grand_transaksi = sum(item["total_transaksi"] or 0 for item in rekap_kasir)
    grand_penjualan = sum(item["total_penjualan"] or Decimal("0.00") for item in rekap_kasir)

    if request.GET.get("export") == "excel":
        headers = ["Nú.", "Username Kasir", "Naran Kompletu", "Totál Transaksaun", "Totál Pagamentu ($)"]
        rows = []
        for idx, k in enumerate(rekap_kasir, start=1):
            full_name = f"{k.get('user__first_name') or ''} {k.get('user__last_name') or ''}".strip() or "-"
            rows.append([
                idx,
                k.get("user__username") or "Sistema",
                full_name,
                k["total_transaksi"] or 0,
                float(k["total_penjualan"] or 0),
            ])
        return _build_excel_response(
            filename=f"relatorio_kasir_{localtime().strftime('%Y%m%d')}.xlsx",
            title="RELATÓRIU DEZEMPEÑU KASIR",
            subtitle=f"Períodu: {dari or 'Hotu-hotu'} to'o {sampai or 'Ohin'} | Imprime: {localtime().strftime('%d/%m/%Y %H:%M')}",
            headers=headers,
            rows=rows,
            total_row=["", "TOTÁL JERÁL", "", grand_transaksi, float(grand_penjualan)],
            currency_cols=[5],
        )

    context = {
        "title": "Relatóriu Kasir (Report Pagamentu Kasir)",
        "rekap_kasir": rekap_kasir,
        "grand_transaksi": grand_transaksi,
        "grand_penjualan": grand_penjualan,
        "dari": dari,
        "sampai": sampai,
        "printed_at": localtime(),
    }
    return render(request, "report/report_kasir.html", context)