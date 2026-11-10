from django.contrib import admin
from .models import *

# Daftarkan semua model keuangan agar muncul di halaman Admin Django
admin.site.register(KasTama)
admin.site.register(KasSai)