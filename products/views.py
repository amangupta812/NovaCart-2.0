from django.core.paginator import Paginator
from django.db.models import Avg, Q
from django.db.models.functions import Coalesce
from django.shortcuts import get_object_or_404, render
from .models import Category, Product


def product_list(request):
    categories = Category.objects.filter(is_active=True)
    products = Product.objects.filter(is_active=True).select_related('category').annotate(
        effective_sort_price=Coalesce('discount_price', 'price')
    )

    query = request.GET.get('q', '').strip()
    category_slug = request.GET.get('category', '').strip()
    min_price = request.GET.get('min_price', '').strip()
    max_price = request.GET.get('max_price', '').strip()
    in_stock = request.GET.get('in_stock', '')
    sort = request.GET.get('sort', 'newest')

    if query:
        products = products.filter(Q(name__icontains=query) | Q(description__icontains=query))
    if category_slug:
        products = products.filter(category__slug=category_slug)
    if min_price:
        try:
            products = products.filter(effective_sort_price__gte=float(min_price))
        except ValueError:
            pass
    if max_price:
        try:
            products = products.filter(effective_sort_price__lte=float(max_price))
        except ValueError:
            pass
    if in_stock == '1':
        products = products.filter(stock__gt=0)

    sort_map = {
        'newest': '-created_at',
        'price_asc': 'effective_sort_price',
        'price_desc': '-effective_sort_price',
    }
    products = products.order_by(sort_map.get(sort, '-created_at'))

    paginator = Paginator(products, 12)
    page_obj = paginator.get_page(request.GET.get('page'))

    return render(
        request,
        'products/list.html',
        {
            'categories': categories,
            'page_obj': page_obj,
            'products': page_obj.object_list,
            'selected_category': category_slug,
            'sort': sort,
        },
    )


def product_detail(request, slug):
    product = get_object_or_404(
        Product.objects.select_related('category').prefetch_related('images', 'reviews__user'),
        slug=slug,
        is_active=True,
    )
    reviews = product.reviews.filter(is_approved=True)
    avg_rating = reviews.aggregate(avg=Avg('rating'))['avg']
    related_products = (
        Product.objects.filter(category=product.category, is_active=True)
        .exclude(id=product.id)
        .select_related('category')[:4]
    )
    return render(
        request,
        'products/detail.html',
        {
            'product': product,
            'reviews': reviews,
            'avg_rating': avg_rating,
            'related_products': related_products,
        },
    )
