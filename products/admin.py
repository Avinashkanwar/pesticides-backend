from django.contrib import admin
from .models import Product

class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'stock', 'purchase_price', 'selling_price', 'dealer')
    list_filter = ('category', 'dealer')
    search_fields = ('name',)

admin.site.register(Product, ProductAdmin)
