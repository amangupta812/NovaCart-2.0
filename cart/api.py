from django.shortcuts import get_object_or_404
from rest_framework import permissions, status, viewsets
from rest_framework.response import Response
from products.models import Product
from .models import Cart, CartItem
from .serializers import CartSerializer


class CartViewSet(viewsets.ViewSet):
    permission_classes = [permissions.IsAuthenticated]

    def list(self, request):
        cart, _ = Cart.objects.get_or_create(user=request.user)
        serializer = CartSerializer(cart)
        return Response(serializer.data)

    def create(self, request):
        product_id = request.data.get('product')
        try:
            quantity = int(request.data.get('quantity', 1))
        except (TypeError, ValueError):
            return Response({'error': 'Invalid quantity.'}, status=status.HTTP_400_BAD_REQUEST)

        if quantity < 1:
            return Response({'error': 'Quantity must be at least 1.'}, status=status.HTTP_400_BAD_REQUEST)

        product = get_object_or_404(Product, id=product_id, is_active=True)
        cart, _ = Cart.objects.get_or_create(user=request.user)
        item, _ = CartItem.objects.get_or_create(
            cart=cart, product=product, defaults={'quantity': 0}
        )

        new_qty = item.quantity + quantity
        if new_qty > product.stock:
            return Response(
                {'error': f'Only {product.stock} unit(s) available in stock.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        item.quantity = new_qty
        item.save()
        return Response(CartSerializer(cart).data, status=status.HTTP_201_CREATED)

    def destroy(self, request, pk=None):
        item = get_object_or_404(CartItem, id=pk, cart__user=request.user)
        item.delete()
        cart, _ = Cart.objects.get_or_create(user=request.user)
        return Response(CartSerializer(cart).data, status=status.HTTP_200_OK)
