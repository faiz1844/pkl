import os
import django
from datetime import datetime, timedelta
import random
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'akuntan.settings')
django.setup()

from kasir.models import MenuItem, Transaction, TransactionItem
from decimal import Decimal

# Create sample transactions for today
items = list(MenuItem.objects.all())

for i in range(8):
    total = Decimal('0')
    transaction = Transaction.objects.create(
        total=0,
        payment=0,
        change=0,
    )

    # pick 2-5 random items
    selected = random.sample(items, random.randint(2, 5))
    for item in selected:
        qty = random.randint(1, 3)
        subtotal = item.price * qty
        total += subtotal
        TransactionItem.objects.create(
            transaction=transaction,
            menu_item=item,
            quantity=qty,
            price=item.price,
            subtotal=subtotal,
        )

    payment = total + Decimal(str(random.choice([0, 0, 0, 5000, 10000, 20000])))
    change = payment - total

    transaction.total = total
    transaction.payment = payment
    transaction.change = change
    transaction.save()

print(f'Dibuat {Transaction.objects.count()} transaksi sample')
