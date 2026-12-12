from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from products.models import Product
from .models import Cart, CartItem


@login_required
def cart_detail(request):
    cart, _ = Cart.objects.get_or_create(user=request.user)
    items = cart.items.select_related('product', 'product__category')
    return render(request, 'cart/cart.html', {'cart': cart, 'items': items})


@login_required
@require_POST
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id, is_active=True)

    try:
        quantity = int(request.POST.get('quantity', 1))
    except (TypeError, ValueError):
        quantity = 1

    if quantity < 1:
        quantity = 1

    if product.stock < 1:
        messages.error(request, f'{product.name} is currently out of stock.')
        return redirect('products:product_detail', slug=product.slug)

    cart, _ = Cart.objects.get_or_create(user=request.user)
    cart_item, _ = CartItem.objects.get_or_create(
        cart=cart,
        product=product,
        defaults={'quantity': 0},
    )

    new_quantity = cart_item.quantity + quantity
    if new_quantity > product.stock:
        messages.warning(
            request,
            f'Only {product.stock} unit(s) of {product.name} available in stock.',
        )
        return redirect('products:product_detail', slug=product.slug)

    cart_item.quantity = new_quantity
    cart_item.save()
    messages.success(request, f'Added {product.name} to your cart.')
    referer = request.META.get('HTTP_REFERER')
    return redirect(referer) if referer else redirect('cart:cart_detail')


@login_required
@require_POST
def update_quantity(request, item_id):
    cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    action = request.POST.get('action')

    if action == 'increase':
        new_quantity = cart_item.quantity + 1
    elif action == 'decrease':
        new_quantity = cart_item.quantity - 1
    else:
        try:
            new_quantity = int(request.POST.get('quantity', cart_item.quantity))
        except (TypeError, ValueError):
            new_quantity = cart_item.quantity

    if new_quantity < 1:
        name = cart_item.product.name
        cart_item.delete()
        messages.info(request, f'Removed {name} from your cart.')
        return redirect('cart:cart_detail')

    if new_quantity > cart_item.product.stock:
        messages.warning(
            request,
            f'Only {cart_item.product.stock} unit(s) of {cart_item.product.name} available.',
        )
        return redirect('cart:cart_detail')

    cart_item.quantity = new_quantity
    cart_item.save()
    return redirect('cart:cart_detail')


@login_required
@require_POST
def remove_item(request, item_id):
    cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    name = cart_item.product.name
    cart_item.delete()
    messages.info(request, f'Removed {name} from your cart.')
    return redirect('cart:cart_detail')
