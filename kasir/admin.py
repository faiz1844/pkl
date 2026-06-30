from django.contrib import admin
from .models import MenuCategory, MenuItem, Transaction, TransactionItem


admin.site.register(MenuCategory)
admin.site.register(MenuItem)
admin.site.register(Transaction)
admin.site.register(TransactionItem)
