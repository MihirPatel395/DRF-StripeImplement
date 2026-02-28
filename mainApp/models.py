from django.contrib.auth.models import User
from django.db import models


# Create your models here.
class Company(models.Model):
    name=models.CharField(max_length=255,unique=True)
    address=models.CharField(max_length=255)
    created_by=models.ForeignKey(User,on_delete=models.CASCADE)

    def __str__(self):
        return f'{self.name}-{self.id}'

class Module(models.Model):
    name=models.CharField(max_length=255)
    description=models.CharField(max_length=255)

    def __str__(self):
        return self.name
    
class SubscriptionPlan(models.Model):
    name=models.CharField(max_length=255,unique=True)
    price_per_month=models.FloatField()
    max_users=models.IntegerField()
    module=models.ManyToManyField(Module)

    def __str__(self):
        return f'{self.name}'

class CompanySubscription(models.Model):
    company=models.ForeignKey(Company,on_delete=models.CASCADE)
    subscription_plan=models.ForeignKey(SubscriptionPlan,on_delete=models.CASCADE)
    start_date=models.DateField()
    end_date=models.DateField()
    is_active=models.BooleanField(default=True)

    @classmethod
    def has_active_plan(cls,company):
        return cls.objects.filter(company=company,is_active=True).exists()
        
    def __str__(self):
        return f'{self.company.name}-{self.is_active}'


class UserRole(models.Model):
    user=models.ForeignKey(User,on_delete=models.DO_NOTHING)
    company=models.ForeignKey(Company,on_delete=models.CASCADE)
    role=models.CharField(choices=[
        ('0','admin'),
        ('1','member'),
    ])
    
    @classmethod
    def get_current_user(cls,company):
        return cls.objects.filter(company=company).count()

class InviteRequests(models.Model):
    user_id=models.IntegerField()
    company_id=models.IntegerField()
    role=models.IntegerField()
    is_used=models.BooleanField(default=False)

    def __str__(self):
        return f'isUsed-{self.is_used}'