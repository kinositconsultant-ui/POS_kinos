from django import forms
from .models import KasTama, KasSai

class FormKasTama(forms.ModelForm):
    class Meta:
        model = KasTama
        fields = ['data_transaksaun', 'deskrisaun', 'nominal']
        widgets = {
            'data_transaksaun': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'deskrisaun': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: Modal tambahan boss'}),
            'nominal': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
        }

class KasSaiForm(forms.ModelForm):
    class Meta:
        model = KasSai
        fields = ['data_transaksaun', 'deskrisaun', 'nominal', 'kategoria']
        widgets = {
            'data_transaksaun': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'deskrisaun': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ezemplu: Selu token elektrisidade fulan ne'}),
            'nominal': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00'}),
            'kategoria': forms.Select(attrs={'class': 'form-select'}), # <-- Mengubah input teks jadi pilihan dropdown
        }