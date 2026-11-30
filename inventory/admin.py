from django.contrib import admin

from produtu.models import *  # Mengambil master produk dari app produtu

from .models import (
    Fornesedor,
    PurchaseOrder,
    PurchaseOrderItem,
    StockSai,
    StockTama,
)


# ==============================================================================
# 1. MANAGEMENT INLINE
# ==============================================================================
class PurchaseOrderItemInline(admin.TabularInline):
    model = PurchaseOrderItem
    extra = 1


# ==============================================================================
# 2. REGISTER MASTER & OPERASIONAL GUDANG
# ==============================================================================
@admin.register(Fornesedor)
class FornesedorAdmin(admin.ModelAdmin):
    list_display = ('naran', 'telefone', 'enderesu')
    search_fields = ('naran', 'telefone')

@admin.register(StockTama)
class StockTamaAdmin(admin.ModelAdmin):
    list_display = ('produtu', 'kuantidade', 'data_tama', 'operador')
    list_filter = ('data_tama',)

@admin.register(StockSai)
class StockSaiAdmin(admin.ModelAdmin):
    list_display = ('produtu', 'kuantidade', 'data_sai', 'operador')
    list_filter = ('data_sai',)


# ==============================================================================
# 3. REGISTER MODUL SOSA / PURCHASES
# ==============================================================================
@admin.register(PurchaseOrder)
class PurchaseOrderAdmin(admin.ModelAdmin):
    list_display = ('no_po', 'fornesedor', 'data_order', 'data_hein', 'status', 'total_folin')
    list_filter = ('status', 'data_order')
    search_fields = ('no_po',)
    inlines = [PurchaseOrderItemInline]
    
