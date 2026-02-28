from rest_framework import serializers
from rest_framework import exceptions
from rest_framework import status
from rest_framework.exceptions import ValidationError
from dateutil.relativedelta import relativedelta
import datetime
from .models import *
from .GlobalResponse import *


# this is not used in the app
class CompanySerializer(serializers.ModelSerializer):
    class Meta:
        model=Company
        fields='__all__'

class GenerateLinkSerializer(serializers.Serializer):
    user_id=serializers.IntegerField()
    role=serializers.CharField()
    # company_id=serializers.CharField(allow_null=True, required=False)


    def validate(self, attrs):
        user_id=attrs.get('user_id')
        role=attrs.get('role')
        
        if user_id and role:
            if not User.objects.filter(id=user_id).exists():
                raise ValidationError("Given User id is incorrect.")
            if not role.lower() in ['admin','member'] :
                raise ValidationError("Given Role is incorrect.")

        return attrs


class InviteMemberSerializer(serializers.Serializer):
    def create(self, validate_data):

        owner_user=self.context['user']
        if Company.objects.filter(created_by=owner_user).exists():
            company=Company.objects.get(created_by=owner_user)
        else:
            raise exceptions.ValidationError("You are not allowed to send link as you are not owner of the Company.")

        if not CompanySubscription.has_active_plan(company=company):
            raise exceptions.ValidationError("Your Company has no active Plan.")


        # username=validate_data['username']
        user_id=self.context['user_id']
        user=User.objects.get(id=user_id)
        if owner_user.id==user.id:
            raise exceptions.ValidationError(f'Owner is not allowed to add as member or admin.')

        
        if UserRole.objects.filter(user=user,company=company).exists():
            raise exceptions.ValidationError(f'{user.username} is already added to {company.name}.')

            
        companySubscription=CompanySubscription.objects.get(company=company,is_active=True)
        current_user=UserRole.get_current_user(company)
        max_users=companySubscription.subscription_plan.max_users

        if not current_user-1<max_users:
            raise exceptions.ValidationError("Your Company has Reached max user limit.")
            
        role_=self.context['status'].lower()
        if  role_.lower() in ['admin','member']:
            if role_ == 'admin':
                role=0
            elif role_ == 'member':
                role=1


        try:
            UserRole.objects.create(
                user=user,
                company=company,
                role=role
            )
            print(f'{user} is added as {role_.lower()} to {company.name}.')

            userrole=UserRole.objects.filter(user=user,company=company).last()
            return userrole
        except:
            pass

    
class StartSubscriptionPlanSerializer(serializers.Serializer):
    plan_id=serializers.IntegerField()
    duration=serializers.IntegerField()

    def validate(self,attrs):
        plan_id=attrs.get('plan_id')
        duration=attrs.get('duration')

        if plan_id and duration:

            if 1 >= int(duration) >=12:
                raise ValidationError("Duration should between 1 to 12.")

            if not SubscriptionPlan.objects.filter(id=plan_id).exists():
                raise ValidationError("Given SubscriptionPlan id is incorrect.")
                
        return attrs

    def create(self, validated_data):
        user=self.context['user']
        if not Company.objects.filter(created_by=user).exists():
            raise exceptions.ValidationError("Subscription purchase by only owner of the Company.")

        company=Company.objects.get(created_by=user)
        if company.created_by==self.context['user']:
            if not CompanySubscription.has_active_plan(company=company):
                subscription_plan=SubscriptionPlan.objects.get(id=validated_data['plan_id'])
                start_date=datetime.datetime.now().date()
                end_date=start_date+relativedelta(months=validated_data['duration'])
                
                companySubscription=CompanySubscription(
                    company=company,
                    subscription_plan=subscription_plan,
                    start_date=start_date,
                    end_date=end_date
                )
                companySubscription.save()
                self.companySubscription=companySubscription
            else:
                raise exceptions.ValidationError("Compnay already have acive Plan")
        else:
            raise exceptions.ValidationError("Subscription only Purchase by Owner.")

        return validated_data

class SubscriptionPlanSerializer(serializers.ModelSerializer):
    class Meta:
        model=SubscriptionPlan
        fields = ['name','price_per_month','max_users','module']

class CreateCompanySerializer(serializers.Serializer):
    name=serializers.CharField()
    address=serializers.CharField()

    def validate(self, attrs):
        # company_name=attrs.get('name')
        owner=self.context['user']

        if Company.objects.filter(created_by=owner).exists():
            raise serializers.ValidationError("One owner can create only one Company")
        if Company.objects.filter(name=attrs.get('name')).exists():
            raise serializers.ValidationError("Company name should be unique.")
        return attrs

    def create(self, validated_data):
        try:
            company=Company(
                name=validated_data['name'],
                address=validated_data['address'],
                created_by=self.context['user']
            )
            company.save()
            self.company=company
            return validated_data
        except Company as e:
           raise exceptions.ValidationError(e)

class UserLoginSerializer(serializers.Serializer):
    try:
        username=serializers.CharField()
        password=serializers.CharField()
    except Exception as e:
        raise exceptions.ValidationError(e)


class UserRegisterSerializer(serializers.ModelSerializer):
    class Meta:
        model=User
        fields=['username','password','first_name']

    def create(self,validate_data):
        try:
            user=User.objects.create(username=validate_data['username'],
                                first_name=validate_data['first_name'])
            user.set_password(validate_data['password'])
            user.save()
            self.user=user
            return validate_data
        except User as e:
            raise exceptions.ValidationError(e)
        # return validate_data
            
    # def validate(self,attrs):
        # if attrs.get('first_name'):  #this step is not required because it gives error by detault
        #     print("first_name is preset")
            # if 'mihir' in attrs['first_name']:
            #     print("Mihir is present in first_name")
            # else:
            #     raise ValidationError("Mihir is not present in first_name")
                # print("Not have Mihir")
                # raise APIException("Mihir is not present in first_name")
        # else:
        #     raise ValidationError("first_name is not present")
        #     print("not have first_name")
        # return attrs