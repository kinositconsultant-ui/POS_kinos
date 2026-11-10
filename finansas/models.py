from django.db import models
import datetime
from produtu.models import *
from vendas.models import *

# ==========================================
# 1. KAS TAMA (PEMASUKAN)
# ==========================================
class KasTama(models.Model):
    TIPE_SUMBER = (
        ('OTOMATIS', 'Otomatis (Dari Penjualan)'),
        ('MANUAL', 'Manual (Input Kasir/Admin)'),
    )
    data_transaksaun = models.DateField(default=datetime.date.today)
    deskrisaun = models.CharField(max_length=255)
    nominal = models.DecimalField(max_digits=12, decimal_places=2)
    sumber = models.CharField(max_length=20, choices=TIPE_SUMBER, default='MANUAL')
    
    def __str__(self):
        return f"{self.data_transaksaun} - {self.deskrisaun} - ${self.nominal}"

    class Meta:
        verbose_name_plural = "Kustu Tama"

# ==========================================
# 2. KAS SAI (PENGELUARAN)
# ==========================================
class KasSai(models.Model):
    KATEGORI_CHOICES = [
        ('Operasional', 'Operasional (Listrik, Air, Internet, nst)'),
        ('Sosa Stock', 'Sosa Stcok / Modal'),
        ('Salary / Staff', 'Salary / Staff'),
        ('Selu-Seluk', 'Selu-Seluk'),
    ]

    data_transaksaun = models.DateField(default=datetime.date.today)
    deskrisaun = models.CharField(max_length=255)
    nominal = models.DecimalField(max_digits=12, decimal_places=2)
    kategoria = models.CharField(max_length=50, choices=KATEGORI_CHOICES, default='Operasional')

    def __str__(self):
        return f"Sai: {self.deskrisaun} - ${self.nominal} ({self.kategoria})"
    
    class Meta:
            verbose_name_plural = "Kustu Sai"
