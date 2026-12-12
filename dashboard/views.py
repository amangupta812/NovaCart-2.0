import json
from decimal import Decimal
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import user_passes_test
from django.db.models import Count, F, Q, Sum
from django.db.models.functions import TruncMonth
from django.shortcuts import get_object_or_404, redirect, render
from orders.models import Order, OrderItem
from products.models import Product

User = get_user_model()


def is_staff_user(user):
    return user.is_authenticated and (user.is_staff or user.is_superuser)


staff_required = user_passes_test(is_staff_user, login_url='accounts:login')


@staff_required
def dashboard_home(request):
    paid_or_delivered = Order.objects.exclude(status='cancelled').filter(
        Q(is_paid=True) | Q(status='delivered')
    )
    total_revenue = paid_or_delivered.aggregate(total=Sum('total_amount'))['total'] or Decimal('0.00')
    total_orders = Order.objects.count()
    total_products = Product.objects.count()
    total_customers = User.objects.filter(is_staff=False, is_superuser=False).count()
    pending_orders = Order.objects.filter(status='pending').count()
    low_stock_products = Product.objects.filter(stock__lte=5, is_active=True).order_by('stock')

    monthly_qs = (
        Order.objects.exclude(status='cancelled')
        .annotate(month=TruncMonth('created_at'))
        .values('month')
        .annotate(revenue=Sum('total_amount'))
        .order_by('month')
    )
    chart_labels = [entry['month'].strftime('%b %Y') for entry in monthly_qs if entry['month']]
    chart_values = [float(entry['revenue'] or 0) for entry in monthly_qs if entry['month']]

    top_products = (
        OrderItem.objects.exclude(order__status='cancelled')
        .values('product_name')
        .annotate(
            total_sold=Sum('quantity'),
            revenue=Sum(F('price') * F('quantity')),
        )
        .order_by('-total_sold')[:5]
    )

    return render(
        request,
        'dashboard/dashboard.html',
        {
            'total_revenue': total_revenue,
            'total_orders': total_orders,
            'total_products': total_products,
            'total_customers': total_customers,
            'pending_orders': pending_orders,
            'low_stock_count': low_stock_products.count(),
            'low_stock_products': low_stock_products[:5],
            'chart_labels_json': json.dumps(chart_labels),
            'chart_values_json': json.dumps(chart_values),
            'top_products': top_products,
        },
    )


@staff_required
def order_manage(request):
    if request.method == 'POST':
        order_id = request.POST.get('order_id')
        new_status = request.POST.get('status')
        valid_statuses = dict(Order.STATUS_CHOICES)

        if order_id and new_status in valid_statuses:
            order = get_object_or_404(Order, id=order_id)
            order.status = new_status
            order.save(update_fields=['status'])
            messages.success(
                request,
                f'Order {order.order_number} status updated to {valid_statuses[new_status]}.',
            )
        return redirect('dashboard:order_manage')

    status_filter = request.GET.get('status', '').strip()
    orders = Order.objects.select_related('user').prefetch_related('items')
    if status_filter:
        orders = orders.filter(status=status_filter)

    return render(
        request,
        'dashboard/orders.html',
        {
            'orders': orders,
            'status_choices': Order.STATUS_CHOICES,
            'status_filter': status_filter,
        },
    )


@staff_required
def product_manage(request):
    if request.method == 'POST':
        product_id = request.POST.get('product_id')
        product = get_object_or_404(Product, id=product_id)
        try:
            stock = int(request.POST.get('stock', product.stock))
            if stock >= 0:
                product.stock = stock
        except (TypeError, ValueError):
            pass
        product.is_active = request.POST.get('is_active') == 'on'
        product.save(update_fields=['stock', 'is_active'])
        messages.success(request, f'Updated {product.name}.')
        return redirect('dashboard:product_manage')

    products = Product.objects.select_related('category').order_by('-created_at')
    return render(request, 'dashboard/products.html', {'products': products})


@staff_required
def customer_list(request):
    customers = (
        User.objects.filter(is_staff=False, is_superuser=False)
        .annotate(order_count=Count('orders'))
        .order_by('-date_joined')
    )
    return render(request, 'dashboard/customers.html', {'customers': customers})
