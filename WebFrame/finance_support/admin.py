from django.contrib import admin

from .models import CaseNote, Customer, Product, SupportCase


class CaseNoteInline(admin.TabularInline):
    model = CaseNote
    extra = 1


class SupportCaseAdmin(admin.ModelAdmin):
    list_display = ["title", "customer", "status", "priority", "assigned_to", "created_at"]
    list_filter = ["status", "priority", "category"]
    search_fields = ["title", "customer__name", "customer__account_number"]
    inlines = [CaseNoteInline]


admin.site.register(Customer)
admin.site.register(Product)
admin.site.register(SupportCase, SupportCaseAdmin)
admin.site.register(CaseNote)
