
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from accounts.permissions import IsDealer, IsCustomerOrBusiness
from .models import Inventory
from .serializers import InventorySerializer


class InventoryListCreateView(generics.ListCreateAPIView):
    serializer_class = InventorySerializer
    permission_classes = [IsAuthenticated, IsDealer]

    def get_queryset(self):
        return Inventory.objects.filter(
            dealer__user=self.request.user
        ).select_related('cylinder_details')

    def perform_create(self, serializer):
        serializer.save(
            dealer=self.request.user.dealer_profile
        )


class InventoryDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = InventorySerializer
    permission_classes = [IsAuthenticated, IsDealer]

    def get_queryset(self):
        return Inventory.objects.filter(
            dealer__user=self.request.user
        ).select_related('cylinder_details')


class CustomerInventoryListView(generics.ListAPIView):
    serializer_class = InventorySerializer
    permission_classes = [IsAuthenticated, IsCustomerOrBusiness]

    def get_queryset(self):
        return Inventory.objects.filter(
            is_available=True,
            available_quantity__gt=0
        ).select_related('cylinder_details')
