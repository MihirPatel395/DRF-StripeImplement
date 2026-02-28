from rest_framework.authentication import BaseAuthentication
from rest_framework_simplejwt.authentication import JWTAuthentication
from .models import *
from django.contrib.auth.models import User
from rest_framework import exceptions

class CustomJWTAuthentication(JWTAuthentication):
    def authenticate(self, request):
        authenticated_user=super().authenticate(request)

        if authenticated_user is None:
            return None
        user,token=authenticated_user

        company_id=int(request.GET.get('company_id'))
        module_id=int(request.GET.get('module_id'))

        if company_id and module_id:
            if not Company.objects.filter(id=company_id).exists():
                raise exceptions.ValidationError("Given Company id is incorrect.")

            if not Module.objects.filter(id=module_id).exists():
                raise exceptions.ValidationError("Given Module id is incorrect.")

        module_name=Module.objects.get(id=module_id).name
        company=Company.objects.get(id=company_id)

        if not CompanySubscription.objects.filter(company=company,is_active=True).exists():
            raise exceptions.ValidationError("Company don't have any active Plan.")


        if UserRole.objects.filter(company=company,user=user).exists() or Company.objects.filter(id=company_id,created_by=user).exists():
            
            companySubscription=CompanySubscription.objects.get(company=company,is_active=True)
            modules=[sub.name for sub in companySubscription.subscription_plan.module.all()]

            if not module_name in modules:
                raise exceptions.AuthenticationFailed(f"{user.username} don't have access of {module_name} module.")
                
            return authenticated_user
            
        raise exceptions.AuthenticationFailed("You don't have Subscription of the Plan.")
