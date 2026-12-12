from decimal import Decimal
from django.core.management.base import BaseCommand
from django.utils.text import slugify
from products.models import Category, Product


SEED_DATA = {
    'Electronics': [
        ('Wireless Headphones', '2999.00', '2499.00', 'Over-ear wireless headphones with deep bass and 30-hour battery.'),
        ('Smart Watch', '4499.00', '3799.00', 'AMOLED fitness smart watch with heart rate and sleep tracking.'),
        ('Bluetooth Speaker', '1999.00', '1599.00', 'Portable waterproof Bluetooth speaker with rich stereo sound.'),
        ('Wireless Earbuds', '2499.00', '1999.00', 'Compact ANC earbuds with fast USB-C charging case.'),
        ('Laptop Stand', '1299.00', '999.00', 'Ergonomic aluminum foldable stand for laptops up to 16 inches.'),
        ('Power Bank', '1799.00', '1499.00', '20000mAh fast-charging power bank with dual USB output.'),
        ('USB-C Cable', '499.00', '349.00', 'Braided 100W fast-charging USB-C to USB-C cable (1.5m).'),
        ('Keyboard', '2299.00', '1899.00', 'Compact mechanical wireless keyboard with tactile switches.'),
        ('Mouse', '999.00', '799.00', 'Ergonomic silent wireless optical mouse with adjustable DPI.'),
        ('Webcam', '2799.00', '2299.00', 'Full HD 1080p USB webcam with built-in noise-canceling mic.'),
    ],
    'Fashion': [
        ('Sunglasses', '1299.00', '999.00', 'Polarized UV400 classic sunglasses with lightweight frame.'),
        ('Sneakers', '3499.00', '2899.00', 'Breathable everyday sneakers with cushioned sole.'),
        ('Leather Wallet', '1199.00', '899.00', 'Slim genuine leather bifold wallet with RFID protection.'),
        ('Handbag', '2999.00', '2499.00', 'Structured faux-leather tote handbag with spacious compartments.'),
        ('T-Shirt', '799.00', '599.00', '100% combed cotton crew-neck t-shirt with relaxed fit.'),
        ('Denim Jacket', '3299.00', '2699.00', 'Classic medium-wash cotton denim jacket for all seasons.'),
        ('Watch', '3999.00', '3299.00', 'Minimalist stainless-steel analog wristwatch with leather strap.'),
        ('Cap', '599.00', '449.00', 'Adjustable breathable cotton twill baseball cap.'),
        ('Backpack', '2199.00', '1799.00', 'Water-resistant 25L everyday backpack with padded laptop sleeve.'),
        ('Hoodie', '1899.00', '1499.00', 'Soft fleece-lined pullover hoodie with kangaroo pocket.'),
    ],
    'Home & Living': [
        ('Coffee Mug', '499.00', '399.00', 'Handcrafted matte ceramic coffee mug (350ml).'),
        ('Desk Lamp', '1599.00', '1299.00', 'Minimalist LED desk lamp with 3 brightness levels.'),
        ('Wall Clock', '1399.00', '1099.00', 'Silent non-ticking modern wall clock for living spaces.'),
        ('Cushion Set', '1199.00', '899.00', 'Set of 2 soft woven cotton throw cushions with covers.'),
        ('Plant Pot', '699.00', '549.00', 'Minimal ceramic indoor planter pot with bamboo tray.'),
        ('Water Bottle', '899.00', '699.00', 'Double-wall insulated stainless-steel bottle (750ml).'),
        ('Bed Sheet', '1999.00', '1599.00', 'Soft 300-thread-count cotton queen bed sheet with pillow covers.'),
        ('Scented Candle', '649.00', '499.00', 'Natural soy wax vanilla & cedarwood scented candle.'),
        ('Storage Box', '999.00', '799.00', 'Foldable fabric storage organizer box with lid.'),
        ('Photo Frame', '749.00', '599.00', 'Matte black wooden photo frame for 8x10 inch prints.'),
    ],
}


class Command(BaseCommand):
    help = 'Seed 3 categories and 30 demo products (10 per category)'

    def handle(self, *args, **options):
        created_count = 0
        skipped_count = 0

        for cat_name, items in SEED_DATA.items():
            category, _ = Category.objects.get_or_create(
                slug=slugify(cat_name),
                defaults={'name': cat_name, 'is_active': True},
            )

            for idx, (name, price, discount_price, description) in enumerate(items):
                slug = slugify(name)
                if Product.objects.filter(slug=slug).exists():
                    skipped_count += 1
                    continue

                Product.objects.create(
                    category=category,
                    name=name,
                    slug=slug,
                    description=description,
                    price=Decimal(price),
                    discount_price=Decimal(discount_price),
                    stock=20,
                    is_active=True,
                    is_featured=(idx < 4),
                )
                created_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f'Done! Created {created_count} product(s), skipped {skipped_count} existing.'
            )
        )
