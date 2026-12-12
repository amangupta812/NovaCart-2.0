from django.urls import path
from . import views

app_name = 'payments'

urlpatterns = [
    path('create/<int:order_id>/', views.create_razorpay_order, name='create_razorpay'),
    path('verify/', views.verify_razorpay, name='verify_razorpay'),
    path('stripe/<int:order_id>/', views.create_stripe_session, name='create_stripe'),
    path('webhook/', views.stripe_webhook, name='stripe_webhook'),
]
