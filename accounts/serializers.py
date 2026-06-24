from rest_framework import serializers
from django.contrib.auth import get_user_model
from dealers.models import Dealer

User = get_user_model()

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'role']

class DealerRegistrationSerializer(serializers.ModelSerializer):
    shop_name = serializers.CharField(max_length=255)
    owner_name = serializers.CharField(max_length=255)
    mobile = serializers.CharField(max_length=15)

    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'shop_name', 'owner_name', 'mobile']
        extra_kwargs = {'password': {'write_only': True}}

    def create(self, validated_data):
        dealer_data = {
            'shop_name': validated_data.pop('shop_name'),
            'owner_name': validated_data.pop('owner_name'),
            'mobile': validated_data.pop('mobile'),
        }
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data.get('email', ''),
            password=validated_data['password'],
            role='Dealer'
        )
        Dealer.objects.create(user=user, **dealer_data)
        return user

class GoogleLoginSerializer(serializers.Serializer):
    id_token = serializers.CharField()
