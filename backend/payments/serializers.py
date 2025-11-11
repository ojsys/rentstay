from rest_framework import serializers
from .models import Payment, RentPayment, CautionFeePool


class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = [
            'id', 'reference', 'payment_type', 'amount', 'status',
            'authorization_url', 'created_at', 'paid_at'
        ]
        read_only_fields = ['id', 'reference', 'status', 'authorization_url', 'created_at', 'paid_at']


class InitializePaymentSerializer(serializers.Serializer):
    payment_type = serializers.ChoiceField(choices=['rent', 'caution_fee'])
    agreement_id = serializers.IntegerField(required=False)
    amount = serializers.DecimalField(max_digits=10, decimal_places=2, required=False)
    description = serializers.CharField(required=False, allow_blank=True)


class RentPaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = RentPayment
        fields = ['id', 'amount', 'due_date', 'is_paid', 'paid_date']
