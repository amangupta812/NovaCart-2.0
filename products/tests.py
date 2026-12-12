from decimal import Decimal
from django.test import TestCase
from .models import Category, Product


class ProductModelTests(TestCase):
    def test_product_create(self):
        category = Category.objects.create(name='Electronics')
        product = Product.objects.create(
            category=category,
            name='Wireless Mouse',
            description='Ergonomic 2.4GHz mouse',
            price=Decimal('999.00'),
            discount_price=Decimal('799.00'),
            stock=10,
        )
        self.assertEqual(product.slug, 'wireless-mouse')
        self.assertEqual(product.effective_price, Decimal('799.00'))
        self.assertTrue(product.in_stock)
