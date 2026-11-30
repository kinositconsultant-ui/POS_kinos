from django import forms

from .models import Customer, Invoice, Penjualan


class FormPenjualan(forms.ModelForm):
    class Meta:
        model = Penjualan
        fields = (
            "no_penjualan",
            "customer",
            "metode_pagamentu",
            "selu_ona",
            "troku",
        )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        field_widgets = {
            "no_penjualan": forms.TextInput(attrs={"class": "form-control"}),
            "customer": forms.Select(attrs={"class": "form-select form-select-sm"}),
            "metode_pagamentu": forms.Select(
                attrs={"class": "form-select form-select-sm"}
            ),
            "selu_ona": forms.NumberInput(attrs={"class": "form-control"}),
            "troku": forms.NumberInput(attrs={"class": "form-control"}),
        }
        for name, widget in field_widgets.items():
            if name in self.fields:
                self.fields[name].widget = widget

        if "customer" in self.fields:
            self.fields["customer"].queryset = Customer.objects.order_by("naran")
            self.fields["customer"].empty_label = "--- Hili Customer ---"

        if "metode_pagamentu" in self.fields:
            self.fields["metode_pagamentu"].choices = Penjualan.METODE
            if not self.initial.get("metode_pagamentu") and not getattr(
                self.instance, "metode_pagamentu", None
            ):
                self.fields["metode_pagamentu"].initial = "CASH"


class FormInvoice(forms.ModelForm):
    class Meta:
        model = Invoice
        fields = (
            "no_invoice",
            "penjualan",
            "data_vencimento",
            "status",
        )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        field_widgets = {
            "no_invoice": forms.TextInput(attrs={"class": "form-control"}),
            "penjualan": forms.Select(attrs={"class": "form-control"}),
            "data_vencimento": forms.DateInput(
                attrs={"type": "date", "class": "form-control"}
            ),
            "status": forms.Select(attrs={"class": "form-control"}),
        }
        for name, widget in field_widgets.items():
            if name in self.fields:
                self.fields[name].widget = widget


class FormCustomer(forms.ModelForm):
    class Meta:
        model = Customer
        fields = "__all__"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        field_widgets = {
            "naran": forms.TextInput(attrs={"class": "form-control"}),
            "telefone": forms.TextInput(attrs={"class": "form-control"}),
            "enderesu": forms.Textarea(
                attrs={"class": "form-control", "rows": 3}
            ),
        }
        for name, widget in field_widgets.items():
            if name in self.fields:
                self.fields[name].widget = widget