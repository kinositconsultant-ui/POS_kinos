from django.urls import path
from . import views

urlpatterns = [
    # Modul Kategoria nian
    path('kategoria/', views.show_ktg, name='ktg_list'),
    path('kategoria/add/', views.add_ktg, name='add_ktg'),
    path('kategoria/update/<int:pk>/', views.update_ktg, name='update_ktg'),
    path('kategoria/delete/<int:pk>/', views.delete_ktg, name='delete_ktg'),

    # Modul Marka nian
    path('marka/', views.show_marka, name='marka_list'),
    path('marka/add/', views.add_marka, name='add_marka'),
    path('marka/update/<int:pk>/', views.edit_marka, name='edit_marka'),
    path('marka/delete/<int:pk>/', views.delete_marka, name='delete_marka'),

    # Modul Produtu nian
    path('', views.show_produtu, name='produtu_list'),
    path('add/', views.add_produtu, name='add_produtu'),
    path('update/<int:pk>/', views.update_produtu, name='update_produtu'),
    path('delete/<int:pk>/', views.delete_produtu, name='delete_produtu'),

    # import Excel nian
    path('marka/import/', views.import_marka_view, name='import_marka'),
    path('kategori/import/', views.import_kategori_view, name='import_ktg'),
    # path('produtu/import/', views.import_produtu_view, name='import_produtu'),
]