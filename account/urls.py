# account/urls.py
from django.urls import path

from . import views

app_name = 'account'

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    path('users/', views.user_list_view, name='user_list'),
    path('users/create/', views.user_create_view, name='user_create'),
    path('users/<int:user_id>/edit/', views.user_edit_view, name='user_edit'),
    path('users/<int:user_id>/delete/', views.user_delete_view, name='user_delete'),

    path('roles/', views.role_list_view, name='role_list'),
    path('roles/<int:role_id>/edit/', views.role_edit_view, name='role_edit'),
    path('roles/<int:role_id>/delete/', views.role_delete_view, name='role_delete'),

    path('login-activity/', views.login_activity_view, name='login_activity'),
    path('audit-log/', views.audit_log_view, name='audit_log'),
]