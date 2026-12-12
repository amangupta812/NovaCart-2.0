from django.contrib import messages
from django.db.models import Q
from django.shortcuts import redirect, render
from products.models import Category, Product
from .models import ContactMessage


def home(request):
    categories = Category.objects.filter(is_active=True)[:6]
    products = Product.objects.filter(is_active=True).select_related('category')

    query = request.GET.get('q', '').strip()
    category_slug = request.GET.get('category', '').strip()

    if query:
        products = products.filter(Q(name__icontains=query) | Q(description__icontains=query))
    if category_slug:
        products = products.filter(category__slug=category_slug)

    context = {
        'categories': categories,
        'products': products[:12],
    }
    return render(request, 'core/home.html', context)


def about_view(request):
    return render(request, 'core/about.html')


def contact_view(request):
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip()
        subject = request.POST.get('subject', '').strip()
        message = request.POST.get('message', '').strip()

        if name and email and subject and message:
            ContactMessage.objects.create(
                name=name,
                email=email,
                subject=subject,
                message=message,
            )
            messages.success(request, 'Thank you! Your message has been sent.')
            return redirect('core:contact')

        messages.error(request, 'Please fill in all fields.')

    return render(request, 'core/contact.html')
