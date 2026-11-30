from django.urls import path

from . import views

urlpatterns = [
    # Modul Fornesedor nian
    path('fornesedor/', views.show_fornesedor, name='fornesedor_list'),
    path('fornesedor/add/', views.add_fornesedor, name='add_fornesedor'),
    path('fornesedor/update/<int:pk>/', views.edit_fornesedor, name='edit_fornesedor'),
    path('fornesedor/delete/<int:pk>/', views.delete_fornesedor, name='delete_fornesedor'),

    # Modul Purchase Order (PO) nian
    path('po/', views.show_po, name='po_list'),
    path('po/add/', views.add_po, name='add_po'),
    path('po/update/<int:pk>/', views.edit_po, name='edit_po'),
    path('po/delete/<int:pk>/', views.delete_po, name='delete_po'),
    path('po/detail/<int:id>/', views.po_detail, name='po_detail'),

    # Inventory nian 
    path('stock-sasan/', views.stock_sasan_view, name='stock_sasan'),
    path('stock-tama/', views.stock_tama_list, name='stock_tama_list'),
    path('stock-sai/', views.stock_sai_list, name='stock_sai_list'),
    path('monitor-stok/', views.laporan_stok_kritis, name='laporan_stok_kritis'),


    # URL Report / Relatorio
    path('relatorio/vendas/', views.report_vendas, name='report_vendas'),
    path('relatorio/sosa/', views.report_sosa, name='report_sosa'),
    path('relatorio/inventory/', views.report_inventory, name='report_inventory'),
    path('relatorio/profit/', views.report_profit, name='report_profit'),
    path('relatorio/kasir/', views.report_kasir, name='report_kasir'),
]