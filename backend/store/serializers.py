from rest_framework import serializers
from .models import Product, Cart, Order


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = ['id', 'name', 'price', 'category', 'image']


class CartSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)
    total_price = serializers.SerializerMethodField()

    class Meta:
        model = Cart
        fields = ['id', 'product', 'quantity', 'total_price']

    def get_total_price(self, obj):
        if obj.product and obj.product.price:
            return obj.product.price * obj.quantity
        return 0


class OrderSerializer(serializers.ModelSerializer):
    class Meta:
        model = Order
        fields = [
            'id',
            'total_amount',
            'customer_name',
            'phone',
            'address',
            'delivery_type',
            'payment_method',
            'status',
            'latitude',
            'longitude',
            'created_at'
        ]