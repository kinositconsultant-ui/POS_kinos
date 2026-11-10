from django.urls import path
from finansas.views import *

app_name = 'finansas'

urlpatterns = [
    path('kustu-tama-sai/', kustu_tama_sai_list, name='kustu_tama_sai_list'),
#     path('kas-tama/', kas_tama_list, name='kas_tama_list'),
#     path('kas-sai/', kas_sai_list, name='kas_sai_list'),
]