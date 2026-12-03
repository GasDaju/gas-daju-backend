
from rest_framework import serializers
from .models import Inventory, CylinderDetails


class InventorySerializer(serializers.ModelSerializer):
    cylinder_name = serializers.CharField(required=False)

    class Meta:
        model = Inventory
        fields = '__all__'
        read_only_fields = ['dealer', 'created_at', 'updated_at']

    def validate_price(self, value):
        if value < 0:
            raise serializers.ValidationError(
                "Price cannot be negative."
            )
        return value

    def to_representation(self, instance):
        data = super().to_representation(instance)

        try:
            data['cylinder_name'] = instance.cylinder_details.cylinder_name
        except CylinderDetails.DoesNotExist:
            data['cylinder_name'] = None

        return data

    def create(self, validated_data):
        cylinder_name = validated_data.pop('cylinder_name', None)

        inventory = Inventory.objects.create(**validated_data)

        if cylinder_name:
            CylinderDetails.objects.create(
                inventory=inventory,
                cylinder_name=cylinder_name
            )

        return inventory

    def update(self, instance, validated_data):
        cylinder_name = validated_data.pop('cylinder_name', None)

        instance = super().update(instance, validated_data)

        if cylinder_name is not None:
            CylinderDetails.objects.update_or_create(
                inventory=instance,
                defaults={'cylinder_name': cylinder_name}
            )

        return instance
