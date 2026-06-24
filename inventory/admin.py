from django.contrib import admin
from .models import InventoryTransaction

class InventoryTransactionAdmin(admin.ModelAdmin):
    list_display = ('product', 'quantity', 'transaction_type', 'created_at')
    list_filter = ('transaction_type',)

admin.site.register(InventoryTransaction, InventoryTransactionAdmin)
