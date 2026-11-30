from django.contrib.auth.models import User
from django.db import models

from produtu.models import Produtu


# ==============================================================================
# BAGIAN 1: MASTER DATA
# ==============================================================================
class Fornesedor(models.Model):
    naran = models.CharField(max_length=150)
    telefone = models.CharField(max_length=30, blank=True, null=True)
    enderesu = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.naran
    
    class Meta:
        verbose_name_plural = "Fornesedor"

# ==============================================================================
# BAGIAN 2: MODUL SOSA / PURCHASE (Transaksi Barang Masuk)
# ==============================================================================
class PurchaseOrder(models.Model):
    STATUS_PO = (
        ('DRAFT', 'Draft'),
        ('APPROVE', 'Aprova Ona'),
        ('RECEIVE', 'Sasan To\'o Ona'),
        ('CANCEL', 'Kansela'),
    )
    no_po = models.CharField(max_length=50, unique=True)
    fornesedor = models.ForeignKey(Fornesedor, on_delete=models.SET_NULL, null=True, blank=True)
    data_order = models.DateField()
    data_hein = models.DateField() 
    status = models.CharField(max_length=20, choices=STATUS_PO, default='DRAFT')
    total_folin = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    data_kriasaun = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"PO: {self.no_po}"

    class Meta:
        verbose_name_plural = "Purchase Order"


class PurchaseOrderItem(models.Model):
    po = models.ForeignKey(PurchaseOrder, on_delete=models.CASCADE, related_name='item_po')
    produtu = models.ForeignKey(Produtu, on_delete=models.SET_NULL, null=True)
    kuantidade = models.IntegerField(default=1)
    folin = models.DecimalField(max_digits=12, decimal_places=2)
    subtotal = models.DecimalField(max_digits=12, decimal_places=2)

# ==============================================================================
# BAGIAN 3: MUTASI STOK
# ==============================================================================
class StockTama(models.Model):
    produtu = models.ForeignKey(Produtu, on_delete=models.CASCADE, related_name="stok_masuk")
    kuantidade = models.PositiveIntegerField(verbose_name="Kuantidade (Qty)")
    data_tama = models.DateTimeField(auto_now_add=True, verbose_name="Data no Oras")
    katalestu = models.TextField(verbose_name="Katalestu (Deskrisaun/Alasan)")
    operador = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)

    def __str__(self):
        return f"Tama: {self.produtu.naran} (+{self.kuantidade})"

    class Meta :
        verbose_name_plural = "Stock Tama"

class StockSai(models.Model):
    produtu = models.ForeignKey(Produtu, on_delete=models.CASCADE, related_name="stok_keluar")
    kuantidade = models.PositiveIntegerField(verbose_name="Kuantidade (Qty)")
    data_sai = models.DateTimeField(auto_now_add=True, verbose_name="Data no Oras")
    katalestu = models.TextField(verbose_name="Katalestu (Deskrisaun/Alasan)")
    operador = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)

    def __str__(self):
        return f"Sai: {self.produtu.naran} (-{self.kuantidade})"

    class Meta :
        verbose_name_plural = "Stock Sai"