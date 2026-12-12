from decimal import Decimal
from django.db import transaction
from rest_framework import permissions, status, viewsets
from rest_framework.response import Response
from cart.models import Cart
from products.models import Product
from .models import Order, OrderItem
from .serializers import OrderSerializer


class OrderViewSet(viewsets.ModelViewSet):
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]
    http_method_names = ['get', 'post', 'head', 'options']

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user).prefetch_related('items')

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        cart, _ = Cart.objects.get_or_create(user=request.user)
        items = list(cart.items.select_related('product'))
        if not items:
            return Response({'error': 'Your cart is empty.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            with transaction.atomic():
                product_ids = [item.product_id for item in items]
                locked = {
                    p.id: p
                    for p in Product.objects.select_for_update().filter(id__in=product_ids)
                }
                for item in items:
                    product = locked.get(item.product_id)
                    if not product or not product.is_active:
                        raise ValueError(f'{item.product.name} is unavailable.')
                    if item.quantity > product.stock:
                        raise ValueError(f'Only {product.stock} unit(s) of {product.name} in stock.')

                order = serializer.save(
                    user=request.user,
                    total_amount=Decimal('0.00'),
                    status='pending',
                    is_paid=False,
                )
                for item in items:
                    product = locked[item.product_id]
                    OrderItem.objects.create(
                        order=order,
                        product=product,
                        product_name=product.name,
                        price=product.effective_price,
                        quantity=item.quantity,
                    )
                    product.stock -= item.quantity
                    product.save(update_fields=['stock'])

                order.recalculate_total()
                cart.items.all().delete()
        except ValueError as exc:
            return Response({'error': str(exc)}, status=status.HTTP_400_BAD_REQUEST)

        return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)
