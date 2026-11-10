from django.urls import path
from . import views

urlpatterns = [
  # Jalur utama langsung menampilkan halaman login kustom Anda
    path('', views.login_view, name='login'),
    
    # Jalur dashboard utama dipindahkan ke /home/
    path('home/', views.home, name='home'),
    
    # Jalur untuk keluar dari sistem (logout)
    path('logout/', views.logout_view, name='logout'),
#   path('', views.home, name='home'),

  # url user role nian
    path('management/roles/', views.role_list_view, name='role_list'),
    path('management/roles/edit/<int:role_id>/', views.role_edit_view, name='role_edit'),
    path('management/roles/delete/<int:role_id>/', views.role_delete_view, name='role_delete'),
    # url user user nian
    path('management/users/', views.user_list_view, name='user_list'),
    path('management/users/edit/<int:user_id>/', views.user_edit_view, name='user_edit'),
    path('management/users/delete/<int:user_id>/', views.user_delete_view, name='user_delete'),
]