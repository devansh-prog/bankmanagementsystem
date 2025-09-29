from rest_framework import serializers
from bankapi.models import User,Transaction

class UserLoginSerializer(serializers.Serializer):
    card_number=serializers.CharField()
    pin=serializers.CharField()

class TransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model=Transaction
        fields=['id','transaction_type','amount','timestamp']

class CreditDebitSerializer(serializers.Serializer):
    amount=serializers.DecimalField(max_digits=10,decimal_places=2)

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model=User
        fields=['name','card_number','balance']
        
class UserCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'name', 'card_number', 'pin', 'balance']

    def validate_card_number(self, value):
        if User.objects.filter(card_number=value).exists():
            raise serializers.ValidationError("Card number already exists.")
        return value