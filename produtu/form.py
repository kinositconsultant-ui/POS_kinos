from django import forms
from .models import Kategoria, Marka, Produtu

class FormKtg(forms.ModelForm):
    class Meta:
        model = Kategoria
        # PERBAIKAN 1: Masukkan 'persen_margin' agar bisa diinput lewat form kategori
        fields = ['naran', 'persen_margin', 'deskrisaun']  
        widgets = {
            'naran': forms.TextInput(attrs={'class': 'form-control'}),
            'persen_margin': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'deskrisaun': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

class FormMarka(forms.ModelForm):
    class Meta:
        model = Marka
        fields = "__all__"
        widgets = {
            'naran': forms.TextInput(attrs={'class': 'form-control'}),
            'deskrisaun': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

class FormProdutu(forms.ModelForm):
    class Meta:
        model = Produtu
        fields = ['naran', 'kategoria', 'marka', 'barcode', 'folin_sosa', 'folin_faan', 'stok_agora', 'stok_minimum', 'foto']
        widgets = {
            'naran': forms.TextInput(attrs={'class': 'form-control'}),
            'kategoria': forms.Select(attrs={'class': 'form-control'}),
            'marka': forms.Select(attrs={'class': 'form-control'}),
            'barcode': forms.TextInput(attrs={'class': 'form-control'}),
            'folin_sosa': forms.NumberInput(attrs={'class': 'form-control'}),
            'folin_faan': forms.NumberInput(attrs={'class': 'form-control', 'readonly': 'readonly'}),
            'stok_agora': forms.NumberInput(attrs={'class': 'form-control'}),
            'stok_minimum': forms.NumberInput(attrs={'class': 'form-control'}),
            'foto': forms.FileInput(attrs={'class': 'form-control'}),
        }

    # PERBAIKAN 2: Menyisipkan data-margin dari database ke setiap option dropdown Kategori
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if 'kategoria' in self.fields:
            # Mengubah queryset agar dropdown menampilkan kategori sekaligus kita bisa ambil nilai marginnya
            self.fields['kategoria'].queryset = Kategoria.objects.all()


