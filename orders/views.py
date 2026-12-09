
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404
from django.db import transaction

from accounts.permissions import IsCustomerOrBusiness, IsDealer
from .models import Order
from .serializers import (
    OrderSerializer,
    DealerOrderStatusSerializer
)


class CustomerOrderListCreateView(generics.ListCreateAPIView):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated, IsCustomerOrBusiness]

    def get_queryset(self):
        return Order.objects.filter(
            customer=self.request.user
        ).select_related(
            'customer',
            'inventory',
            'inventory__cylinder_details'
        )

    def perform_create(self, serializer):
        inventory = serializer.validated_data['inventory']
        quantity = serializer.validated_data['quantity']

        if not inventory.is_available or inventory.available_quantity <= 0:
            raise ValidationError(
                "This inventory is currently unavailable."
            )

        if quantity > inventory.available_quantity:
            raise ValidationError(
                "Requested quantity exceeds available stock."
            )

        serializer.save(
            customer=self.request.user,
            dealer=inventory.dealer
        )


class CustomerOrderCancelView(generics.GenericAPIView):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated, IsCustomerOrBusiness]

    def post(self, request, pk):
        with transaction.atomic():
            order = get_object_or_404(
                Order.objects.select_for_update().filter(
                    customer=request.user
                ),
                pk=pk
            )

            if order.status != Order.Status.PENDING:
                raise ValidationError(
                    "Only pending orders can be cancelled."
                )

            order.status = Order.Status.CANCELLED
            order.save(update_fields=['status'])

        return Response(
            OrderSerializer(
                order,
                context=self.get_serializer_context()
            ).data,
            status=status.HTTP_200_OK
        )


class DealerOrderListView(generics.ListAPIView):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated, IsDealer]

    def get_queryset(self):
        return Order.objects.filter(
            dealer__user=self.request.user
        ).select_related(
            'customer',
            'inventory',
            'inventory__cylinder_details'
        ).order_by('-created_at')


class DealerOrderStatusUpdateView(generics.UpdateAPIView):
    serializer_class = DealerOrderStatusSerializer
    permission_classes = [IsAuthenticated, IsDealer]
    http_method_names = ['patch']

    def get_queryset(self):
        return Order.objects.filter(
            dealer__user=self.request.user
        )

    def perform_update(self, serializer):
        order = self.get_object()
        new_status = serializer.validated_data.get('status')

        if new_status not in [
            Order.Status.ACCEPTED,
            Order.Status.REJECTED,
            Order.Status.COMPLETED
        ]:
            raise ValidationError("Invalid order status.")

        if order.status == Order.Status.PENDING:
            if new_status not in [
                Order.Status.ACCEPTED,
                Order.Status.REJECTED
            ]:
                raise ValidationError(
                    "Pending orders can only be accepted or rejected."
                )

        elif order.status == Order.Status.ACCEPTED:
            if new_status != Order.Status.COMPLETED:
                raise ValidationError(
                    "Accepted orders can only be completed."
                )

        else:
            raise ValidationError(
                "This order cannot be updated from its current status."
            )

        serializer.save()
