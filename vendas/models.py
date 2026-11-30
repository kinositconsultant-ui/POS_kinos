from django.contrib.auth.models import User
from django.db import models

from produtu.models import *


class Customer(models.Model):
    naran = models.CharField(max_length=150)
    telefone = models.CharField(max_length=30, blank=True, null=True)
    enderesu = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.naran

    class Meta:
        verbose_name_plural = "Customer"


# ============ Model ba Fa'an Kassir nian ==============


class Penjualan(models.Model):
    METODE = (
        ("CASH", "Cash"),
        ("TRANSFER", "Transfers"),
    )
    no_penjualan = models.CharField(max_length=50, unique=True)
    customer = models.ForeignKey(
        Customer, on_delete=models.SET_NULL, null=True, blank=True
    )

    # Field lama dipertahankan untuk kompatibilitas, tapi dibuat nullable
    produtu = models.ForeignKey(
        Produtu, on_delete=models.SET_NULL, null=True, blank=True
    )
    kuantidade = models.IntegerField(default=1, blank=True, null=True)

    data_penjualan = models.DateTimeField(auto_now_add=True)
    total_folin = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    metode_pagamentu = models.CharField(max_length=20, choices=METODE, default="CASH")
    selu_ona = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    troku = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return self.no_penjualan

    class Meta:
        verbose_name_plural = "Vendas"


class PenjualanItem(models.Model):
    penjualan = models.ForeignKey(
        Penjualan, on_delete=models.CASCADE, related_name="item_penjualan"
    )
    produtu = models.ForeignKey(Produtu, on_delete=models.SET_NULL, null=True)
    kuantidade = models.IntegerField(default=1)
    folin_faan = models.DecimalField(max_digits=12, decimal_places=2)
    subtotal = models.DecimalField(max_digits=12, decimal_places=2)

    def __str__(self):
        produtu_naran = self.produtu.naran if self.produtu else "Deleted"
        return (
            f"{self.kuantidade}x {produtu_naran} "
            f"(PJ: {self.penjualan.no_penjualan})"
        )


class Invoice(models.Model):
    STATUS = (
        ("UNPAID", "Seidauk Selu"),
        ("PAID", "Selu Ona"),
        ("CANCEL", "Kansela"),
    )
    no_invoice = models.CharField(max_length=50, unique=True)
    penjualan = models.OneToOneField(Penjualan, on_delete=models.CASCADE)
    data_vencimento = models.DateField()
    status = models.CharField(max_length=20, choices=STATUS, default="UNPAID")

    def __str__(self):
        return self.no_invoice

    class Meta:
        verbose_name_plural = "Invoice"