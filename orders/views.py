from decimal import Decimal
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import F
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST
from cart.models import Cart
from products.models import Product
from .forms import CheckoutForm
from .models import Order, OrderItem


def _get_checkout_initial(user):
    initial = {'email': user.email, 'country': 'India'}
    default_addr = user.addresses.filter(is_default=True).first() or user.addresses.first()
    if default_addr:
        addr_text = default_addr.address_line_1
        if default_addr.address_line_2:
            addr_text = f'{addr_text}, {default_addr.address_line_2}'
        initial.update({
            'full_name': default_addr.full_name,
            'phone': default_addr.phone,
            'address': addr_text,
            'city': default_addr.city,
            'state': default_addr.state,
            'postal_code': default_addr.postal_code,
            'country': default_addr.country,
        })
    return initial


@login_required
def checkout(request):
    cart, _ = Cart.objects.get_or_create(user=request.user)
    items = cart.items.select_related('product')
    if not items.exists():
        messages.warning(request, 'Your cart is empty. Add items before checkout.')
        return redirect('cart:cart_detail')

    form = CheckoutForm(initial=_get_checkout_initial(request.user))
    return render(
        request,
        'orders/checkout.html',
        {'form': form, 'cart': cart, 'items': items},
    )


@login_required
@require_POST
def create_order(request):
    is_ajax = request.headers.get('X-Requested-With') == 'XMLHttpRequest'
    payment_method = request.POST.get('payment_method', 'cod')
    cart, _ = Cart.objects.get_or_create(user=request.user)
    items = list(cart.items.select_related('product'))
    if not items:
        if is_ajax:
            return JsonResponse({'error': 'Your cart is empty.'}, status=400)
        messages.warning(request, 'Your cart is empty.')
        return redirect('cart:cart_detail')

    form = CheckoutForm(request.POST)
    if not form.is_valid():
        if is_ajax:
            return JsonResponse({'error': 'Please fill all shipping fields correctly.'}, status=400)
        return render(
            request,
            'orders/checkout.html',
            {'form': form, 'cart': cart, 'items': items},
        )

    try:
        with transaction.atomic():
            product_ids = [item.product_id for item in items]
            locked_products = {
                p.id: p
                for p in Product.objects.select_for_update().filter(id__in=product_ids)
            }

            for item in items:
                product = locked_products.get(item.product_id)
                if not product or not product.is_active:
                    raise ValueError(f'{item.product.name} is no longer available.')
                if item.quantity > product.stock:
                    raise ValueError(
                        f'Only {product.stock} unit(s) of {product.name} left in stock.'
                    )

            data = form.cleaned_data
            order = Order.objects.create(
                user=request.user,
                full_name=data['full_name'],
                email=data['email'],
                phone=data['phone'],
                address=data['address'],
                city=data['city'],
                state=data['state'],
                postal_code=data['postal_code'],
                country=data['country'],
                total_amount=Decimal('0.00'),
                status='pending',
                is_paid=False,
            )

            for item in items:
                product = locked_products[item.product_id]
                OrderItem.objects.create(
                    order=order,
                    product=product,
                    product_name=product.name,
                    price=product.effective_price,
                    quantity=item.quantity,
                )
                product.stock -= item.quantity
                product.save(update_fields=['stock'])

            order.recalculate_total()
            cart.items.all().delete()

    except ValueError as exc:
        if is_ajax:
            return JsonResponse({'error': str(exc)}, status=400)
        messages.error(request, str(exc))
        return redirect('cart:cart_detail')

    if is_ajax:
        return JsonResponse({
            'order_id': order.id,
            'order_number': order.order_number,
            'payment_method': payment_method,
            'redirect_url': reverse('orders:order_detail', args=[order.id]),
        })

    messages.success(request, f'Order {order.order_number} placed successfully (Cash on Delivery)!')
    return redirect('orders:order_detail', order_id=order.id)


@login_required
def order_list(request):
    orders = Order.objects.filter(user=request.user).prefetch_related('items')
    return render(request, 'orders/order_list.html', {'orders': orders})


@login_required
def order_detail(request, order_id):
    order = get_object_or_404(
        Order.objects.prefetch_related('items'),
        id=order_id,
        user=request.user,
    )
    return render(request, 'orders/order_detail.html', {'order': order})


@login_required
@require_POST
def cancel_order(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    if order.status not in ('pending', 'confirmed'):
        messages.error(request, 'Only Pending or Confirmed orders can be cancelled.')
        return redirect('orders:order_detail', order_id=order.id)

    with transaction.atomic():
        for item in order.items.select_related('product'):
            if item.product_id:
                Product.objects.filter(id=item.product_id).update(
                    stock=F('stock') + item.quantity
                )
        order.status = 'cancelled'
        order.save(update_fields=['status'])

    messages.info(request, f'Order {order.order_number} has been cancelled.')
    return redirect('orders:order_detail', order_id=order.id)
