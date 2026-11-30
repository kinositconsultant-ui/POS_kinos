from django import forms
from django.forms import inlineformset_factory

from produtu.models import *  # Mengambil master produk dari aplikasi produtu

from .models import Fornesedor, PurchaseOrder, PurchaseOrderItem


class PurchaseOrderForm(forms.ModelForm):
    class Meta:
        model = PurchaseOrder
        fields = ['no_po', 'fornesedor', 'data_order', 'data_hein', 'status']
        widgets = {
            'no_po': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: P01'}),
            'fornesedor': forms.Select(attrs={'class': 'form-control'}),
            'data_order': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'data_hein': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
        }

# Formset PO mengambil data master produk lintas-aplikasi
PurchaseOrderItemFormSet = inlineformset_factory(
    PurchaseOrder, 
    PurchaseOrderItem,
    fields=['produtu', 'kuantidade', 'folin'],
    extra=3,
    widgets={
        'produtu': forms.Select(attrs={'class': 'form-control'}),
        'kuantidade': forms.NumberInput(attrs={'class': 'form-control', 'min': '1'}),
        'folin': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
    },
    can_delete=True
)


class FormFornesedor(forms.ModelForm):
    class Meta:
        model = Fornesedor
        fields = "__all__"
        widgets = {
            'naran': forms.TextInput(attrs={'class': 'form-control'}),
            'telefone': forms.TextInput(attrs={'class': 'form-control'}),
            'enderesu': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }