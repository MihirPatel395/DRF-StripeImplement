from django.db import models

# Create your models here.
class StripePayments(models.Model):
    amount=models.DecimalField(max_digits=5, decimal_places=2)
    currency=models.CharField(max_length=255)

    checkout_session_id=models.CharField(max_length=255,unique=True)
    payment_method=models.CharField(max_length=255)
    product_id=models.CharField(max_length=255)
    product_name=models.CharField(max_length=255)
    user_email=models.CharField(max_length=255)
    
    created_at=models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.product_name}-{self.amount}"