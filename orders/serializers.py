from rest_framework import serializers
from .models import Order, OrderItem


class OrderItemSerializer(serializers.ModelSerializer):
    subtotal = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)

    class Meta:
        model = OrderItem
        fields = ('id', 'product', 'product_name', 'price', 'quantity', 'subtotal')


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = (
            'id',
            'order_number',
            'full_name',
            'email',
            'phone',
            'address',
            'city',
            'state',
            'postal_code',
            'country',
            'total_amount',
            'status',
            'is_paid',
            'items',
            'created_at',
        )
        read_only_fields = ('order_number', 'total_amount', 'status', 'is_paid')
