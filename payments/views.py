import json
import razorpay
import stripe
from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404
from django.urls import reverse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from orders.models import Order
from .models import Payment


@login_required
@require_POST
def create_razorpay_order(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user, is_paid=False)
    amount_paise = int(order.total_amount * 100)

    client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))
    rzp_order = client.order.create({
        'amount': amount_paise,
        'currency': 'INR',
        'receipt': order.order_number,
        'payment_capture': 1,
    })

    Payment.objects.update_or_create(
        order=order,
        defaults={
            'user': request.user,
            'payment_method': 'razorpay',
            'transaction_id': rzp_order['id'],
            'amount': order.total_amount,
            'status': 'pending',
        },
    )

    return JsonResponse({
        'razorpay_order_id': rzp_order['id'],
        'amount': amount_paise,
        'currency': 'INR',
        'key_id': settings.RAZORPAY_KEY_ID,
        'order_number': order.order_number,
    })


@login_required
@require_POST
def verify_razorpay(request):
    try:
        data = json.loads(request.body) if request.content_type == 'application/json' else request.POST
    except json.JSONDecodeError:
        return JsonResponse({'status': 'failed', 'error': 'Invalid payload'}, status=400)

    razorpay_order_id = data.get('razorpay_order_id', '')
    razorpay_payment_id = data.get('razorpay_payment_id', '')
    razorpay_signature = data.get('razorpay_signature', '')

    payment = get_object_or_404(
        Payment,
        transaction_id=razorpay_order_id,
        user=request.user,
    )
    order = payment.order

    client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))
    try:
        client.utility.verify_payment_signature({
            'razorpay_order_id': razorpay_order_id,
            'razorpay_payment_id': razorpay_payment_id,
            'razorpay_signature': razorpay_signature,
        })
    except razorpay.errors.SignatureVerificationError:
        payment.status = 'failed'
        payment.save(update_fields=['status'])
        return JsonResponse({'status': 'failed', 'error': 'Signature verification failed'}, status=400)

    with transaction.atomic():
        payment.status = 'completed'
        payment.transaction_id = razorpay_payment_id
        payment.save(update_fields=['status', 'transaction_id'])

        order.is_paid = True
        order.status = 'confirmed'
        order.save(update_fields=['is_paid', 'status'])

    return JsonResponse({
        'status': 'success',
        'redirect_url': reverse('orders:order_detail', args=[order.id]),
    })


@login_required
@require_POST
def create_stripe_session(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user, is_paid=False)
    stripe.api_key = settings.STRIPE_SECRET_KEY

    line_items = [
        {
            'price_data': {
                'currency': 'inr',
                'product_data': {'name': item.product_name},
                'unit_amount': int(item.price * 100),
            },
            'quantity': item.quantity,
        }
        for item in order.items.all()
    ]

    success_url = request.build_absolute_uri(reverse('orders:order_detail', args=[order.id]))
    cancel_url = request.build_absolute_uri(reverse('orders:order_detail', args=[order.id]))

    session = stripe.checkout.Session.create(
        line_items=line_items,
        mode='payment',
        metadata={'order_id': str(order.id)},
        success_url=success_url,
        cancel_url=cancel_url,
    )

    Payment.objects.update_or_create(
        order=order,
        defaults={
            'user': request.user,
            'payment_method': 'stripe',
            'transaction_id': session.id,
            'amount': order.total_amount,
            'status': 'pending',
        },
    )

    return JsonResponse({
        'session_id': session.id,
        'url': session.url,
        'public_key': settings.STRIPE_PUBLIC_KEY,
    })


@csrf_exempt
@require_POST
def stripe_webhook(request):
    payload = request.body
    sig_header = request.META.get('HTTP_STRIPE_SIGNATURE', '')
    stripe.api_key = settings.STRIPE_SECRET_KEY

    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, settings.STRIPE_WEBHOOK_SECRET
        )
    except (ValueError, stripe.error.SignatureVerificationError):
        return HttpResponse(status=400)

    event_type = event['type']
    session = event['data']['object']
    order_id = session.get('metadata', {}).get('order_id')

    if event_type == 'checkout.session.completed' and order_id:
        with transaction.atomic():
            order = Order.objects.filter(id=order_id).first()
            if order:
                Payment.objects.update_or_create(
                    order=order,
                    defaults={
                        'user': order.user,
                        'payment_method': 'stripe',
                        'transaction_id': session.get('payment_intent') or session.get('id'),
                        'amount': order.total_amount,
                        'status': 'completed',
                    },
                )
                order.is_paid = True
                order.status = 'confirmed'
                order.save(update_fields=['is_paid', 'status'])

    elif event_type in ('checkout.session.expired', 'payment_intent.payment_failed') and order_id:
        Payment.objects.filter(order_id=order_id).update(status='failed')

    return HttpResponse(status=200)
