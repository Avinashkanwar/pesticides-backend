from rest_framework import serializers
from .models import Sale, Debtor, Customer

class CustomerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Customer
        fields = ['id', 'name', 'mobile', 'village']

class SaleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Sale
        fields = '__all__'

class DebtorSerializer(serializers.ModelSerializer):
    customer = CustomerSerializer(read_only=True)

    class Meta:
        model = Debtor
        fields = ['id', 'customer', 'sale', 'total_debt', 'paid_amount', 'due_amount', 'created_at']
