
from rest_framework import serializers
from .models import Order
from accounts.models import User
from inventory.models import Inventory, CylinderDetails


class CustomerOrderDetailsSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            'id',
            'full_name',
            'phone_number',
            'location',
        ]


class CylinderDetailsSerializer(serializers.ModelSerializer):
    class Meta:
        model = CylinderDetails
        fields = [
            'cylinder_name',
        ]


class InventoryOrderDetailsSerializer(serializers.ModelSerializer):
    cylinder_details = CylinderDetailsSerializer(read_only=True)

    class Meta:
        model = Inventory
        fields = [
            'id',
            'brand',
            'cylinder_type',
            'cylinder_details',
        ]


class OrderSerializer(serializers.ModelSerializer):
    customer_details = CustomerOrderDetailsSerializer(
        source='customer',
        read_only=True
    )

    inventory_details = InventoryOrderDetailsSerializer(
        source='inventory',
        read_only=True
    )

    class Meta:
        model = Order
        fields = '__all__'

        read_only_fields = [
            'customer',
            'dealer',
            'status',
            'created_at',
            'updated_at',
        ]

    def validate_quantity(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                "Quantity must be greater than zero."
            )
        return value


class DealerOrderStatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = Order
        fields = ['status']
