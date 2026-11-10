from django import forms
from .models import Penjualan, Invoice, Customer

class FormPenjualan(forms.ModelForm):
    class Meta:
        model = Penjualan
        fields = ['no_penjualan', 'customer', 'metode_pagamentu', 'selu_ona', 'troku']
        widgets = {
            'no_penjualan': forms.TextInput(attrs={'class': 'form-control'}),
            'customer': forms.Select(attrs={'class': 'form-control'}),
            'metode_pagamentu': forms.Select(attrs={'class': 'form-control'}),
            'selu_ona': forms.NumberInput(attrs={'class': 'form-control'}),
            'troku': forms.NumberInput(attrs={'class': 'form-control'}),
        }

class FormInvoice(forms.ModelForm):
    class Meta:
        model = Invoice
        fields = ['no_invoice', 'penjualan', 'data_vencimento', 'status']
        widgets = {
            'no_invoice': forms.TextInput(attrs={'class': 'form-control'}),
            'penjualan': forms.Select(attrs={'class': 'form-control'}),
            'data_vencimento': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
        }

class FormCustomer(forms.ModelForm):
    class Meta:
        model = Customer
        fields = "__all__"
        widgets = {
            'naran': forms.TextInput(attrs={'class': 'form-control'}),
            'telefone': forms.TextInput(attrs={'class': 'form-control'}),
            'enderesu': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }