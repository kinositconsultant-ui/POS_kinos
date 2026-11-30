from django.urls import path
from . import views

app_name = "finansas"

urlpatterns = [
    path("kustu-tama-sai/", views.kustu_tama_sai_list, name="kustu_tama_sai_list"),
    path("kustu-tama-sai/export-csv/", views.export_kustu_tama_sai_csv, name="export_kustu_tama_sai_csv"),
]