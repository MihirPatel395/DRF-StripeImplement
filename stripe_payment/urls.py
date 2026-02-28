from django.urls import path
from .views import *

urlpatterns = [
    path('check',Check.as_view(),name='check'),
    path('shop',shop,name='shop'),
    path('purchase',Purchase.as_view(),name='purchase'),  

    path('webhook',Webhook.as_view(),name='webhook'),

    path('payment_success',PaymentSuccess.as_view(),name='payment_success'),
    path('payment_failed',PaymentFailed.as_view(),name='payment_failed'),

]
