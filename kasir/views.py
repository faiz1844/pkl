from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse, HttpResponse
from django.db.models import Sum, Count
from django.utils import timezone
from django.contrib import messages
from django.views.decorators.csrf import csrf_exempt
from decimal import Decimal
import json
from datetime import datetime, timedelta

from .models import MenuCategory, MenuItem, Transaction, TransactionItem
from .forms import MenuItemForm, MenuCategoryForm


def dashboard(request):
    today = timezone.localdate()
    start_of_month = today.replace(day=1)

    today_transactions = Transaction.objects.filter(transaction_date__date=today)
    month_transactions = Transaction.objects.filter(transaction_date__date__gte=start_of_month)

    today_omzet = today_transactions.aggregate(s=Sum('total'))['s'] or 0
    month_omzet = month_transactions.aggregate(s=Sum('total'))['s'] or 0
    today_count = today_transactions.count()
    total_items = MenuItem.objects.count()
    total_categories = MenuCategory.objects.count()

    recent_transactions = Transaction.objects.all()[:10]

    context = {
        'today_omzet': today_omzet,
        'month_omzet': month_omzet,
        'today_count': today_count,
        'total_items': total_items,
        'total_categories': total_categories,
        'recent_transactions': recent_transactions,
    }
    return render(request, 'kasir/dashboard.html', context)


def menu_list(request):
    categories = MenuCategory.objects.all()
    items = MenuItem.objects.select_related('category').all()
    item_form = MenuItemForm()
    category_form = MenuCategoryForm()

    if request.method == 'POST':
        if 'add_item' in request.POST:
            item_form = MenuItemForm(request.POST)
            if item_form.is_valid():
                item_form.save()
                messages.success(request, 'Menu berhasil ditambahkan!')
                return redirect('menu_list')
        elif 'add_category' in request.POST:
            category_form = MenuCategoryForm(request.POST)
            if category_form.is_valid():
                category_form.save()
                messages.success(request, 'Kategori berhasil ditambahkan!')
                return redirect('menu_list')
        elif 'edit_item' in request.POST:
            item_id = request.POST.get('item_id')
            item = get_object_or_404(MenuItem, id=item_id)
            item_form = MenuItemForm(request.POST, instance=item)
            if item_form.is_valid():
                item_form.save()
                messages.success(request, 'Menu berhasil diupdate!')
                return redirect('menu_list')
        elif 'delete_item' in request.POST:
            item_id = request.POST.get('item_id')
            item = get_object_or_404(MenuItem, id=item_id)
            item.delete()
            messages.success(request, 'Menu berhasil dihapus!')
            return redirect('menu_list')

    context = {
        'categories': categories,
        'items': items,
        'item_form': item_form,
        'category_form': category_form,
    }
    return render(request, 'kasir/menu_list.html', context)


def pos(request):
    categories = MenuCategory.objects.all()
    items = MenuItem.objects.filter(is_available=True, stock__gt=0).select_related('category')

    context = {
        'categories': categories,
        'items': items,
    }
    return render(request, 'kasir/pos.html', context)


@csrf_exempt
def process_transaction(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            cart_items = data.get('items', [])
            payment = Decimal(str(data.get('payment', 0)))

            if not cart_items:
                return JsonResponse({'success': False, 'error': 'Keranjang belanja kosong!'})

            total = Decimal('0')
            items_data = []

            for item in cart_items:
                menu_item = get_object_or_404(MenuItem, id=item['id'])
                qty = int(item['quantity'])

                if qty > menu_item.stock:
                    return JsonResponse({
                        'success': False,
                        'error': f'Stok {menu_item.name} tidak mencukupi! (Stok: {menu_item.stock})'
                    })

                subtotal = menu_item.price * qty
                total += subtotal
                items_data.append({
                    'menu_item': menu_item,
                    'quantity': qty,
                    'price': menu_item.price,
                    'subtotal': subtotal,
                })

            if payment < total:
                return JsonResponse({
                    'success': False,
                    'error': 'Pembayaran kurang!'
                })

            change = payment - total

            transaction = Transaction.objects.create(
                total=total,
                payment=payment,
                change=change,
            )

            for item_data in items_data:
                TransactionItem.objects.create(
                    transaction=transaction,
                    menu_item=item_data['menu_item'],
                    quantity=item_data['quantity'],
                    price=item_data['price'],
                    subtotal=item_data['subtotal'],
                )
                menu_item = item_data['menu_item']
                menu_item.stock -= item_data['quantity']
                menu_item.save()

            return JsonResponse({
                'success': True,
                'transaction_id': transaction.id,
                'total': float(total),
                'payment': float(payment),
                'change': float(change),
            })

        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})

    return JsonResponse({'success': False, 'error': 'Invalid request'})


def receipt(request, transaction_id):
    transaction = get_object_or_404(Transaction.objects.prefetch_related('items__menu_item'), id=transaction_id)
    items = transaction.items.all()
    return render(request, 'kasir/receipt.html', {
        'transaction': transaction,
        'items': items,
    })


def transaction_history(request):
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    transactions = Transaction.objects.prefetch_related('items__menu_item').all()

    if start_date:
        transactions = transactions.filter(transaction_date__date__gte=datetime.strptime(start_date, '%Y-%m-%d').date())
    if end_date:
        transactions = transactions.filter(transaction_date__date__lte=datetime.strptime(end_date, '%Y-%m-%d').date())

    context = {
        'transactions': transactions,
        'start_date': start_date or '',
        'end_date': end_date or '',
    }
    return render(request, 'kasir/transaction_history.html', context)


def report(request):
    today = timezone.localdate()
    report_type = request.GET.get('type', 'daily')
    date_str = request.GET.get('date', today.strftime('%Y-%m-%d'))

    if report_type == 'daily':
        try:
            report_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            report_date = today

        transactions = Transaction.objects.filter(transaction_date__date=report_date)
        total_omzet = transactions.aggregate(s=Sum('total'))['s'] or 0
        total_transactions = transactions.count()

        items_sold = TransactionItem.objects.filter(
            transaction__transaction_date__date=report_date
        ).values('menu_item__name').annotate(
            total_qty=Sum('quantity'),
            total_revenue=Sum('subtotal')
        ).order_by('-total_qty')

        context = {
            'report_type': 'daily',
            'report_date': report_date,
            'total_omzet': total_omzet,
            'total_transactions': total_transactions,
            'items_sold': items_sold,
            'transactions': transactions,
        }
        return render(request, 'kasir/report.html', context)

    else:
        try:
            report_date = datetime.strptime(date_str, '%Y-%m').date()
        except ValueError:
            report_date = today

        year = report_date.year
        month = report_date.month

        transactions = Transaction.objects.filter(
            transaction_date__date__year=year,
            transaction_date__date__month=month,
        )
        total_omzet = transactions.aggregate(s=Sum('total'))['s'] or 0
        total_transactions = transactions.count()

        daily_report = (
            transactions
            .extra({'day': "strftime('%%d', transaction_date)"})
            .values('day')
            .annotate(
                daily_total=Sum('total'),
                daily_count=Count('id')
            )
            .order_by('day')
        )

        items_sold = TransactionItem.objects.filter(
            transaction__transaction_date__date__year=year,
            transaction__transaction_date__date__month=month,
        ).values('menu_item__name').annotate(
            total_qty=Sum('quantity'),
            total_revenue=Sum('subtotal')
        ).order_by('-total_qty')

        context = {
            'report_type': 'monthly',
            'report_date': report_date,
            'report_year': year,
            'report_month': month,
            'total_omzet': total_omzet,
            'total_transactions': total_transactions,
            'daily_report': daily_report,
            'items_sold': items_sold,
        }
        return render(request, 'kasir/report.html', context)
