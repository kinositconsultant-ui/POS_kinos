import datetime

from django.conf import settings
from django.db import models
from django.utils import timezone

METODE_PEMBAYARAN_CHOICES = (
    ("CASH", "Cash / Tunai"),
    ("TRANSFER", "Transfer / Bank"),
)


class KasTama(models.Model):
    TIPE_SUMBER = (
        ("OTOMATIS", "Automátiku (Husi Vendasun)"),
        ("MANUAL", "Manuál (Input Kasir/Admin)"),
    )

    penjualan = models.ForeignKey(
        "vendas.Penjualan",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="kas_tama_entries",
    )
    data_transaksaun = models.DateField(default=datetime.date.today)
    deskrisaun = models.CharField(max_length=255)
    nominal = models.DecimalField(max_digits=12, decimal_places=2)
    sumber = models.CharField(max_length=20, choices=TIPE_SUMBER, default="MANUAL")
    metode_pembayaran = models.CharField(
        max_length=20, choices=METODE_PEMBAYARAN_CHOICES, default="CASH"
    )
    no_referensi = models.CharField(max_length=80, blank=True, null=True)
    dibuat_oleh = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="kas_tama_dibuat",
    )
    created_at = models.DateTimeField(default=timezone.now, editable=False)

    def __str__(self):
        return f"{self.data_transaksaun} - {self.deskrisaun} - ${self.nominal}"

    class Meta:
        ordering = ("-data_transaksaun", "-id")
        verbose_name_plural = "Kustu Tama"


class KasSai(models.Model):
    KATEGORI_CHOICES = (
        ("Operasional", "Operasional (Eletrisidade, Bee, Internet, nst)"),
        ("Sosa Stock", "Sosa Stock / Modál"),
        ("Salary / Staff", "Saláriu / Funsionáriu"),
        ("Selu-Seluk", "Selu-Seluk"),
    )
    purchase_order = models.ForeignKey(
        "inventory.PurchaseOrder",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="kas_sai_entries",
    )
    data_transaksaun = models.DateField(default=datetime.date.today)
    deskrisaun = models.CharField(max_length=255)
    nominal = models.DecimalField(max_digits=12, decimal_places=2)
    kategoria = models.CharField(
        max_length=50, choices=KATEGORI_CHOICES, default="Operasional"
    )
    metode_pembayaran = models.CharField(
        max_length=20, choices=METODE_PEMBAYARAN_CHOICES, default="CASH"
    )
    no_referensi = models.CharField(max_length=80, blank=True, null=True)
    dibuat_oleh = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="kas_sai_dibuat",
    )
    created_at = models.DateTimeField(default=timezone.now, editable=False)

    def __str__(self):
        return f"Sai: {self.deskrisaun} - ${self.nominal} ({self.kategoria})"

    class Meta:
        ordering = ("-data_transaksaun", "-id")
        verbose_name_plural = "Kustu Sai"