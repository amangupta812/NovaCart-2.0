from decimal import Decimal
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from cart.models import Cart, CartItem
from products.models import Category, Product
from .models import Order

User = get_user_model()


class OrderAndApiAuthTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='buyer',
            email='buyer@example.com',
            password='StrongPass123!',
        )
        self.category = Category.objects.create(name='Books')
        self.product = Product.objects.create(
            category=self.category,
            name='Django Mastery',
            description='Complete Django guide',
            price=Decimal('500.00'),
            stock=5,
        )

    def test_order_create(self):
        self.client.login(email='buyer@example.com', password='StrongPass123!')
        cart = Cart.objects.create(user=self.user)
        CartItem.objects.create(cart=cart, product=self.product, quantity=2)

        response = self.client.post(
            reverse('orders:create_order'),
            {
                'full_name': 'Buyer One',
                'email': 'buyer@example.com',
                'phone': '9876543210',
                'address': '123 MG Road',
                'city': 'Pune',
                'state': 'MH',
                'postal_code': '411001',
                'country': 'India',
                'payment_method': 'cod',
            },
        )
        self.assertEqual(response.status_code, 302)
        order = Order.objects.get(user=self.user)
        self.assertEqual(order.total_amount, Decimal('1000.00'))
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 3)
        self.assertEqual(cart.items.count(), 0)

    def test_api_auth_401(self):
        api_client = APIClient()
        self.assertEqual(api_client.get('/api/orders/').status_code, 401)
        self.assertEqual(api_client.get('/api/cart/').status_code, 401)
