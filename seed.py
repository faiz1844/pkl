import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'akuntan.settings')
django.setup()

from kasir.models import MenuCategory, MenuItem, Transaction, TransactionItem
from decimal import Decimal

cats = [
    'Makanan',
    'Minuman',
    'Cemilan',
    'Kopi',
    'Jus',
]

for c in cats:
    MenuCategory.objects.get_or_create(name=c)

items_data = [
    ('Makanan', 'Nasi Goreng', 25000, 50),
    ('Makanan', 'Mie Goreng', 20000, 50),
    ('Makanan', 'Ayam Goreng', 30000, 40),
    ('Makanan', 'Sate Ayam', 35000, 30),
    ('Makanan', 'Bakso', 25000, 45),
    ('Minuman', 'Es Teh Manis', 5000, 100),
    ('Minuman', 'Teh Hangat', 5000, 100),
    ('Minuman', 'Es Jeruk', 8000, 80),
    ('Minuman', 'Air Mineral', 5000, 100),
    ('Kopi', 'Kopi Hitam', 15000, 60),
    ('Kopi', 'Kopi Susu', 18000, 60),
    ('Kopi', 'Cappuccino', 22000, 40),
    ('Kopi', 'Espresso', 20000, 50),
    ('Kopi', 'Mocha', 25000, 40),
    ('Jus', 'Jus Alpukat', 15000, 30),
    ('Jus', 'Jus Mangga', 15000, 30),
    ('Jus', 'Jus Jambu', 15000, 30),
    ('Jus', 'Jus Stroberi', 18000, 30),
    ('Cemilan', 'Pisang Goreng', 10000, 40),
    ('Cemilan', 'Kentang Goreng', 15000, 35),
    ('Cemilan', 'Roti Bakar', 12000, 30),
    ('Cemilan', 'Siomay', 15000, 40),
    ('Cemilan', 'Batagor', 15000, 40),
    ('Cemilan', 'Martabak', 25000, 25),
]

for cat_name, name, price, stock in items_data:
    cat = MenuCategory.objects.get(name=cat_name)
    MenuItem.objects.get_or_create(
        category=cat,
        name=name,
        defaults={
            'price': Decimal(str(price)),
            'stock': stock,
            'is_available': True,
        }
    )

item_count = MenuItem.objects.count()
cat_count = MenuCategory.objects.count()
print(f'Seed data berhasil!')
print(f'  - {cat_count} kategori')
print(f'  - {item_count} menu')
print(f'  - Username: admin, Password: admin123')
