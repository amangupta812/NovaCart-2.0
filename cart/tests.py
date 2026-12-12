from decimal import Decimal
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from products.models import Category, Product
from .models import CartItem

User = get_user_model()


class CartStockTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='cartuser',
            email='cart@example.com',
            password='StrongPass123!',
        )
        self.category = Category.objects.create(name='Gadgets')
        self.product = Product.objects.create(
            category=self.category,
            name='USB Hub',
            description='4-port USB 3.0 hub',
            price=Decimal('499.00'),
            stock=2,
        )

    def test_cart_add_stock_check(self):
        self.client.login(email='cart@example.com', password='StrongPass123!')
        # Adding within stock succeeds
        self.client.post(reverse('cart:add_to_cart', args=[self.product.id]), {'quantity': 2})
        item = CartItem.objects.get(cart__user=self.user, product=self.product)
        self.assertEqual(item.quantity, 2)

        # Adding beyond stock is blocked on backend
        self.client.post(reverse('cart:add_to_cart', args=[self.product.id]), {'quantity': 1})
        item.refresh_from_db()
        self.assertEqual(item.quantity, 2)
