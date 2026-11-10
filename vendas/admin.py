from django.contrib import admin
from produtu.models import *
from .models import (
    Customer, Penjualan, PenjualanItem, Invoice
)

# ==============================================================================
# 1. MANAGEMENT INLINE
# ==============================================================================
class PenjualanItemInline(admin.TabularInline):
    model = PenjualanItem
    extra = 1

# ==============================================================================
# 2. REGISTER DATA CUSTOMER
# ==============================================================================
@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ('naran', 'telefone', 'enderesu')
    search_fields = ('naran', 'telefone')


# ==============================================================================
# 3. REGISTER MODUL FAAN / SALES & INVOICE
# ==============================================================================
@admin.register(Penjualan)
class PenjualanAdmin(admin.ModelAdmin):
    list_display = ('no_penjualan', 'customer', 'data_penjualan', 'total_folin', 'metode_pagamentu', 'selu_ona', 'troku')
    list_filter = ('metode_pagamentu', 'data_penjualan')
    search_fields = ('no_penjualan',)
    inlines = [PenjualanItemInline]

@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ('no_invoice', 'penjualan', 'data_vencimento', 'status')
    list_filter = ('status', 'data_vencimento')
    search_fields = ('no_invoice',)