
from django.db import models
from dealers.models import DealerProfile


class Inventory(models.Model):

    class CylinderType(models.TextChoices):
        DOMESTIC = 'DOMESTIC', 'Domestic'
        COMMERCIAL = 'COMMERCIAL', 'Commercial'

    dealer = models.ForeignKey(
        DealerProfile,
        on_delete=models.CASCADE,
        related_name='inventory'
    )

    brand = models.CharField(max_length=100)


    cylinder_type = models.CharField(
        max_length=20,
        choices=CylinderType.choices
    )

    available_quantity = models.PositiveIntegerField(default=0)
    price = models.DecimalField(
    max_digits=10,
    decimal_places=2,
    default=0
)

    is_available = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.brand

class CylinderDetails(models.Model):
    inventory = models.OneToOneField(
        Inventory,
        on_delete=models.CASCADE,
        related_name='cylinder_details'
    )
    cylinder_name = models.CharField(max_length=100)

    def __str__(self):
        return self.cylinder_name
