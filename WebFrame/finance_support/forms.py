from django import forms

from .models import CaseNote, Customer, SupportCase


class CustomerForm(forms.ModelForm):
    class Meta:
        model = Customer
        fields = ["name", "email", "phone", "account_number"]


class SupportCaseForm(forms.ModelForm):
    class Meta:
        model = SupportCase
        fields = [
            "customer",
            "product",
            "title",
            "category",
            "priority",
            "status",
            "assigned_to",
        ]


class CustomerSupportCaseForm(forms.ModelForm):
    class Meta:
        model = SupportCase
        fields = ["product", "title", "category", "priority"]


class CaseNoteForm(forms.ModelForm):
    class Meta:
        model = CaseNote
        fields = ["note"]
