from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

from account import views as account_views
from core_pos import views as core_views

urlpatterns = [
    path("", account_views.login_view, name="login"),
    path("admin/", admin.site.urls),
    path("", include("mainApp.urls")),
    path("produtu/", include("produtu.urls")),
    path("inventory/", include("inventory.urls")),
    path("vendas/", include("vendas.urls")),
    path("finansas/", include("finansas.urls")),
    path("account/", include(("account.urls", "account"), namespace="account_portal")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

handler403 = core_views.custom_403
handler404 = core_views.custom_404
handler500 = core_views.custom_500