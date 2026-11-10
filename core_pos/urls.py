from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('mainApp.urls')),
    # 2. Manajemen Master Produk, Kategori, Merek
    path('produtu/', include('produtu.urls')),
    
    # 3. Operasional Gudang (Tama, Sai, Transfer, Verifika)
    path('inventory/', include('inventory.urls')),
    
    # 4. Transaksi Kasir & POS
    path('vendas/', include('vendas.urls')),

    # 5. Finansas nian
    path('finansas/', include('finansas.urls')),
    
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

