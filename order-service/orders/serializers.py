from rest_framework import serializers

from .models import Order, OrderItem


class OrderItemSerializer(serializers.ModelSerializer):
    subtotal = serializers.ReadOnlyField()

    class Meta:
        model = OrderItem
        fields = [
            'id',
            'product_id',
            'product_name',
            'product_image',
            'quantity',
            'unit_price',
            'subtotal',
        ]


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = [
            'id',
            'user_id',
            'total_price',
            'status',
            'shipping_address',
            'shipping_name',
            'shipping_phone',
            'note',
            'items',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'user_id', 'total_price', 'status', 'created_at', 'updated_at']


class OrderCreateSerializer(serializers.Serializer):
    shipping_address = serializers.CharField()
    shipping_name = serializers.CharField(max_length=255)
    shipping_phone = serializers.CharField(max_length=15)
    payment_method = serializers.ChoiceField(
        choices=['credit_card', 'cod', 'bank_transfer', 'e_wallet', 'momo', 'zalopay'],
        default='cod',
    )
    note = serializers.CharField(required=False, default='', allow_blank=True)


class OrderStatusUpdateSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=['pending', 'confirmed', 'paid', 'shipping', 'delivered', 'cancelled'])
