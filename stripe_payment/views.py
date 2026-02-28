from django.shortcuts import render,redirect
from rest_framework.views import APIView
from rest_framework.response import Response
from django.http import HttpResponse
from django.conf import settings
from django.urls import reverse
import stripe
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .GlobalResponse import *
from .utils import *
from .models import *

stripe.api_key=settings.STRIPE_SECRET_KEY
BASE_URL=settings.BASE_URL

# Create your views here.
class Purchase(APIView):
    # @try_except()
    def post(self,request):
        YOUR_DOMAIN=BASE_URL

        price_id=request.POST.get('price_id')
        # print('price_id',price_id)
        # price_id='prod_SEgg0yGNu6e3nA'

        checkout_session=create_checkout_session(price_id)

        print(checkout_session.url)
        return redirect(checkout_session.url, code=303)

@try_except()
def shop(request):
    product=get_stripe_product()
    context={
        'products':product,
    }
    return render(request,'stripe_payment/product.html',context)

class Check(APIView):
    @try_except()
    def get(self,request):
        products=get_stripe_product('prod_SEgg0yGNu6e3nA')            
        
        return Response({
            'products':products
        })

class Webhook(APIView):
    @try_except()
    @csrf_exempt
    def post(self,request):
        print("webhook is called...")
        payload=request.body
        signature_header=request.META['HTTP_STRIPE_SIGNATURE']
        webhook_secret=settings.STRIPE_WEBHOOK_SECRET

        try:
            event=stripe.Webhook.construct_event(
                payload,
                signature_header,
                webhook_secret
            )
        except Exception as e:
            return CustomeResponse("Exception occured in webhook event construction.",status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        # print("\nevent:",event)

        # for checkout.session.completed
        model_data=create_stripe_payment_obj(event)

        stripePayment,created=StripePayments.objects.get_or_create(
            amount=model_data['amount'],
            currency=model_data['currency'],
            checkout_session_id=model_data['checkout_session_id'],
            payment_method=model_data['payment_method'],
            product_id=model_data['product_id'],
            product_name=model_data['product_name'],
            user_email=model_data['user_email']
        )
        
        if created:
            print("created Successfully")
        else:
            print("something error in creation of StripePayment...")
        
        # print("\n",model_data)

        return Response(None)
        return Response({
            'webhook':"Webhook",
            'link':f'{BASE_URL}{reverse("webhook")}'
        })

class PaymentSuccess(APIView):
    @try_except()
    def get(self,request):
        checkout_get_session_id=request.GET.get('session_id')
        checkout_session_id=request.session.get('session_id')

        print(checkout_session_id)
        return Response({
            'Payment':True,
            'Method':'Get',
            'checkout_session_id':checkout_session_id,
            'checkout_get_session_id':checkout_get_session_id,
            'Shop Link':f'{BASE_URL}{reverse("shop")}'
        })
    
class PaymentFailed(APIView):
    @try_except()
    def get(self,request):
        checkout_session_id=request.GET.get('session_id')
        return Response({
            'Payment':False,
            'Method':'Get',
            'checkout_session_id':checkout_session_id,
            'Shop Link':f'{BASE_URL}{reverse("shop")}'
        })