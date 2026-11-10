from django.contrib import admin
from .models import Kategoria, Marka, Produtu

@admin.register(Kategoria)
class KategoriaAdmin(admin.ModelAdmin):
    list_display = ('naran', 'deskrisaun')
    search_fields = ('naran',)

@admin.register(Marka)
class MarkaAdmin(admin.ModelAdmin):
    list_display = ('naran', 'deskrisaun')
    search_fields = ('naran',)


# 1. Membuat Filter Kustom untuk Stok Menipis & Habis
class StokKritisFilter(admin.SimpleListFilter):
    title = 'Status Stok' # Judul filter di sidebar kanan admin
    parameter_name = 'status_stok'

    def lookups(self, request, model_admin):
        return (
            ('habis', 'Stok Habis (0)'),
            ('menipis', 'Stok Menipis (1 - 5)'),
        )

    def queryset(self, request, queryset):
        if self.value() == 'habis':
            return queryset.filter(stok_agora__lte=0)
        if self.value() == 'menipis':
            return queryset.filter(stok_agora__gt=0, stok_agora__lte=5)
        return queryset


@admin.register(Produtu)
class ProdukAdmin(admin.ModelAdmin):
    list_display = ('naran', 'barcode', 'kategoria', 'marka', 'folin_sosa', 'folin_faan', 'stok_agora', 'butuh_restock')
    
    # 2. Tambahkan StokKritisFilter di sini bersama filter lainnya
    list_filter = (StokKritisFilter, 'kategoria', 'marka')
    
    search_fields = ('naran', 'barcode')