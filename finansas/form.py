from decimal import Decimal

from django import forms

from .models import KasSai, KasTama


class FormKasTama(forms.ModelForm):
    class Meta:
        model = KasTama
        fields = ["data_transaksaun", "deskrisaun", "nominal", "metode_pembayaran", "no_referensi"]
        widgets = {
            "data_transaksaun": forms.DateInput(attrs={"type": "date", "class": "form-control"}),
            "deskrisaun": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "Ezemplu: Modál adisionál"}
            ),
            "nominal": forms.NumberInput(
                attrs={"class": "form-control", "step": "0.01", "min": "0.01", "placeholder": "0.00"}
            ),
            "metode_pembayaran": forms.Select(attrs={"class": "form-select"}),
            "no_referensi": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "Opsionál (nú. kuitansi / ref)"}
            ),
        }

    def clean_nominal(self):
        nominal = self.cleaned_data.get("nominal")
        if nominal is None or nominal <= Decimal("0.00"):
            raise forms.ValidationError("Nominál tenke boot liu husi $0.00.")
        return nominal


class KasSaiForm(forms.ModelForm):
    class Meta:
        model = KasSai
        fields = [
            "data_transaksaun",
            "deskrisaun",
            "nominal",
            "kategoria",
            "metode_pembayaran",
            "no_referensi",
        ]
        widgets = {
            "data_transaksaun": forms.DateInput(attrs={"type": "date", "class": "form-control"}),
            "deskrisaun": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "Ezemplu: Selu token eletrisidade fulan ne'e"}
            ),
            "nominal": forms.NumberInput(
                attrs={"class": "form-control", "step": "0.01", "min": "0.01", "placeholder": "0.00"}
            ),
            "kategoria": forms.Select(attrs={"class": "form-select"}),
            "metode_pembayaran": forms.Select(attrs={"class": "form-select"}),
            "no_referensi": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "Opsionál (nú. nota / ref)"}
            ),
        }

    def clean_nominal(self):
        nominal = self.cleaned_data.get("nominal")
        if nominal is None or nominal <= Decimal("0.00"):
            raise forms.ValidationError("Nominál tenke boot liu husi $0.00.")
        return nominal