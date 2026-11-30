from django.urls import path

from . import views

urlpatterns = [
    # -----------------------------------------------------------------
    # MODUL DASHBOARD KASIR (BARU)
    # -----------------------------------------------------------------
    path('kasir/dashboard/', views.dashboard_kasir, name='dashboard_kasir'),
    

    # Modul Customer nian
    path('customer/', views.show_customer, name='customer_list'),
    path('customer/add/', views.add_customer, name='add_customer'),
    path('customer/edit/<int:pk>/', views.edit_customer, name='edit_customer'),
    path('customer/delete/<int:pk>/', views.delete_customer, name='delete_customer'),

    # Modul Penjualan / Fa'an nian
    path('penjualan/', views.show_penjualan, name='faan_list'),
    path('penjualan/add/', views.add_penjualan, name='add_penjualan'),
    path('penjualan/edit/<int:pk>/', views.edit_penjualan, name='edit_penjualan'),
    path('penjualan/delete/<int:pk>/', views.delete_penjualan, name='delete_penjualan'),
    path('api/produtu/<int:produtu_id>/', views.get_produtu_detail, name='api_produtu_detail'),

    # Modul Retur Penjualan / Retur Fa'an nian
    # path('penjualan/retur/', views.show_retur_penjualan, name='retur_jual_list'),
    # path('penjualan/retur/add/', views.add_retur_penjualan, name='add_retur_jual'),

    # Modul Invoice & Piutang nian
    path('invoice/', views.invoice_list, name='invoice_list'),
    path('invoice/detail/<int:pk>/', views.invoice_detail, name='invoice_detail'),
]