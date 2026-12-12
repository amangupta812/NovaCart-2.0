from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.dashboard_home, name='dashboard_home'),
    path('orders/', views.order_manage, name='order_manage'),
    path('products/', views.product_manage, name='product_manage'),
    path('customers/', views.customer_list, name='customer_list'),
]
