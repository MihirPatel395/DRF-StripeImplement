import functools
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.response import Response
from rest_framework import status
import stripe
from django.conf import settings
from django.urls import reverse
from mainApp.GlobalResponse import *

def get_tokens_for_user(user):
    refresh = RefreshToken.for_user(user)
    return {
        'refresh': str(refresh),
        'access': str(refresh.access_token),
    }

def try_except():
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                return DefualtResponse(str(e))
                # return Response({
                #     "Error":str(e)
                # },status.HTTP_500_INTERNAL_SERVER_ERROR
                # )
                
        return wrapper
    return decorator

@try_except()
def get_stripe_product(product_id=None):

    if product_id:
        product=stripe.Product.retrieve(product_id)
        prices=stripe.Price.list(product=product_id)
        price=prices.data[0]
        product_price=price.unit_amount/100
        print(product)
        return {
            'id':product['id'],
            'name':product['name'],
            'price_id':product['default_price'],
            'description':product['description'],
            'price':product_price
        }

    product_list=stripe.Product.list()
    products=[]
    for product in product_list:
        prices=stripe.Price.list(product=product['id'])
        price=prices['data'][0]['unit_amount']/100
        products.append({
            'id':product['id'],
            'name':product['name'],
            'price_id':product['default_price'],
            'description':product['description'],
            'price':price
        })
    return products

def create_checkout_session(price_id=None):
    YOUR_DOMAIN=settings.BASE_URL

    if price_id:
        return stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=[
                {
                    # Provide the exact Price ID (for example, price_1234) of the product you want to sell
                    # or list of this
                    'price':price_id,
                    'quantity': 1,
                },
            ],
            mode='payment',
            # customer_creation='always',

            success_url=f'{YOUR_DOMAIN}{reverse("payment_success")}',
            cancel_url=f'{YOUR_DOMAIN}{reverse("payment_failed")}',
        )

    return None
        
def create_stripe_payment_obj(event):
    print('event:',event)
    if event['type']=='checkout.session.completed':
        session=event['data']['object']

        model_data={}
        model_data['amount']=session['amount_total']/100 #done

        if session.get('presentment_details') is not None:
            model_data['currency']=session.get('presentment_details').get('presentment_currency')  #done
        else:
            model_data['currency']='usd'

        model_data['payment_method']=session['payment_method_types'][0] #done
        model_data['is_paid']=session['payment_status'] #done
        
        checkout_session_id=session.get('id')
        model_data['checkout_session_id']=checkout_session_id #done

        line_item=stripe.checkout.Session.list_line_items(checkout_session_id).data[0]
        model_data['product_id']=line_item['price']['product'] #done
        model_data['product_name']=line_item['description'] #done
        
        
        customer=session.get('customer_details')
        model_data['user_email']=customer['email'] #done
        return model_data