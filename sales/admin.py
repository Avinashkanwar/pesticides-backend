from django.contrib import admin
from .models import Customer, Sale, SaleItem, Debtor

class SaleItemInline(admin.TabularInline):
    model = SaleItem
    extra = 1

class SaleAdmin(admin.ModelAdmin):
    list_display = ('id', 'dealer', 'customer', 'total_amount', 'paid_amount', 'is_credit', 'created_at')
    list_filter = ('is_credit', 'dealer', 'created_at')
    inlines = [SaleItemInline]

class DebtorAdmin(admin.ModelAdmin):
    list_display = ('customer', 'dealer', 'due_amount', 'total_debt', 'paid_amount')
    list_filter = ('dealer',)

admin.site.register(Customer)
admin.site.register(Sale, SaleAdmin)
admin.site.register(SaleItem)
admin.site.register(Debtor, DebtorAdmin)
