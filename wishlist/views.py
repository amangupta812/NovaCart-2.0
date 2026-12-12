from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from cart.models import Cart, CartItem
from products.models import Product
from .models import Wishlist


@login_required
def wishlist_view(request):
    items = Wishlist.objects.filter(user=request.user).select_related(
        'product', 'product__category'
    )
    return render(request, 'wishlist/wishlist.html', {'items': items})


@login_required
@require_POST
def add_to_wishlist(request, product_id):
    product = get_object_or_404(Product, id=product_id, is_active=True)
    _, created = Wishlist.objects.get_or_create(user=request.user, product=product)
    if created:
        messages.success(request, f'Added {product.name} to your wishlist.')
    else:
        messages.info(request, f'{product.name} is already in your wishlist.')
    referer = request.META.get('HTTP_REFERER')
    return redirect(referer) if referer else redirect('wishlist:wishlist_view')


@login_required
@require_POST
def remove_from_wishlist(request, product_id):
    item = get_object_or_404(Wishlist, user=request.user, product_id=product_id)
    name = item.product.name
    item.delete()
    messages.info(request, f'Removed {name} from your wishlist.')
    return redirect('wishlist:wishlist_view')


@login_required
@require_POST
def move_to_cart(request, product_id):
    wishlist_item = get_object_or_404(Wishlist, user=request.user, product_id=product_id)
    product = wishlist_item.product

    if not product.is_active or product.stock < 1:
        messages.error(request, f'{product.name} is currently out of stock.')
        return redirect('wishlist:wishlist_view')

    cart, _ = Cart.objects.get_or_create(user=request.user)
    cart_item, _ = CartItem.objects.get_or_create(
        cart=cart,
        product=product,
        defaults={'quantity': 0},
    )

    if cart_item.quantity + 1 > product.stock:
        messages.warning(
            request,
            f'Only {product.stock} unit(s) of {product.name} available in stock.',
        )
        return redirect('wishlist:wishlist_view')

    cart_item.quantity += 1
    cart_item.save()
    wishlist_item.delete()
    messages.success(request, f'Moved {product.name} to your cart.')
    return redirect('wishlist:wishlist_view')
