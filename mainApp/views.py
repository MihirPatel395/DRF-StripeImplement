from django.urls import reverse
from django.contrib.auth import authenticate

from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework import status
from rest_framework import permissions

from .serializer import *
from .CustomeAuthentication import *
from .GlobalResponse import *
from .utils import *

from django.conf import settings
from cryptography.fernet import Fernet
import logging
import requests

BASE_URL=settings.BASE_URL


class CheckCron(APIView):
    @try_except()
    def get(self,request):
        allCompanySubscription=CompanySubscription.objects.filter(is_active=True)
        today=datetime.datetime.today().date()
        for sub in allCompanySubscription:
            if today == sub.end_date:
                sub.is_active=False
                sub.save()
                print(f'Subscription of {sub.company.name} is expired.')
        return CustomeResponse("Cron Job complete",status.HTTP_200_OK)


class ModuleAccess(APIView):
    authentication_classes=[CustomJWTAuthentication]

    @try_except()
    def post(self,request):
        try:
            return Response({"Access":'True'})
        except Exception as e:
            return CustomeResponse(e,status.HTTP_500_INTERNAL_SERVER_ERROR)  
    
class ModuleView(APIView):
    @try_except()
    def get(self,request):
        user=request.user
        company_id=int(request.GET.get('company_id'))

        if Company.objects.filter(id=company_id).exists():
            if UserRole.objects.filter(company_id=company_id,user=user).exists() or Company.objects.filter(id=company_id,created_by=user).exists():
                if CompanySubscription.objects.filter(company_id=company_id,is_active=True).exists():
                    companySubscription=CompanySubscription.objects.filter(company_id=company_id,is_active=True).first()
                
                    modules=[_.name for _ in companySubscription.subscription_plan.module.all()]

                    return CustomeResponse({"Modules":modules},status.HTTP_200_OK)
                else:
                    return CustomeResponse("Compnay don't have Active Subscription Plan",status.HTTP_404_NOT_FOUND)
            else:
                return CustomeResponse("Your not part of the Company.",status.HTTP_401_UNAUTHORIZED)
        return CustomeResponse("Company is not exists with given company id.",status.HTTP_400_BAD_REQUEST)


class GenerateInviteLink(APIView):
    @try_except()
    def post(self,request):
        serializer=GenerateLinkSerializer(data=request.data)
        if serializer.is_valid():

            user_id=request.data.get('user_id')
            role=request.data.get('role')
            company_id=request.data.get('company_id')
            
            company_id_given=True
            
            if not company_id:
                company_id_given=False

            if company_id_given:
                company_id=int(company_id)
            else:
                if Company.objects.filter(created_by=request.user).exists():
                    company_id=Company.objects.get(created_by=request.user).id
                    print("company_id",company_id)
                else:
                    return CustomeResponse(f"company_id is required.",status.HTTP_400_BAD_REQUEST)

            try:
                invited_user=User.objects.get(id=user_id)
            except:
                invited_user=None

            # only owner and admins can generate links once
            if invited_user:
                if  not Company.objects.filter(id=company_id).exists():
                    return CustomeResponse(f"Company id is incorrect.",status.HTTP_404_NOT_FOUND)

                if Company.objects.filter(id=company_id,created_by=request.user).exists() or UserRole.objects.filter(company_id=company_id,role=0,user=request.user).exists():
                    if not CompanySubscription.objects.filter(company_id=company_id).exists():
                        return CustomeResponse(f"Company don't have active Subscription plan.",status.HTTP_404_NOT_FOUND)
                    
                    if not Company.objects.filter(created_by_id=invited_user.id).exists():
                        return CustomeResponse(f"Invited User it self Owner of the Company.",status.HTTP_400_BAD_REQUEST)
                    
                    if UserRole.objects.filter(company_id=company_id,role=1,user=invited_user).exists():
                        return CustomeResponse(f"{invited_user.username} is already added as Member in the Company.",status.HTTP_406_NOT_ACCEPTABLE)
                    
                    if role.lower() == 'admin':
                        role_=0
                    elif role.lower() == 'member':
                        role_=1
                    
                    invitedRequest,created=InviteRequests.objects.get_or_create(
                        company_id=company_id,
                        user_id=user_id,
                        role=role_
                    )

                    if created:
                        # Encryption 
                        query_param=f'company_id={company_id}&role={role}&user_id={user_id}'.encode()
                        key = Fernet.generate_key()
                        cipher_suite = Fernet(key)
                        
                        encrypted_param=cipher_suite.encrypt(query_param)

                        url=reverse('InviteAccept')
                        final_link_=f'{BASE_URL}{url}?val={encrypted_param.decode()}&key={key.decode()}'
                        
                        return CustomeResponse({'Invite Link':final_link_},status.HTTP_201_CREATED)

                    return CustomeResponse("Owner or Admin can able to create link only once .",status.HTTP_403_FORBIDDEN)

                return CustomeResponse("Only owner and admins of the Company can generate the Request.",status.HTTP_401_UNAUTHORIZED)
                
            else:
                return CustomeResponse('Invited User is not exists..',status.HTTP_404_NOT_FOUND)

        return CustomeResponse(serializer.errors,status.HTTP_400_BAD_REQUEST)


        # response=requests.post('http://localhost:8000'+url,params={
        #     'status':status,
        #     'user_id':user_id,
        #     'company_id':company_id
        # })

class InviteAccept(APIView):
    @try_except()
    def post(self,request):
        # current user can accept invite
        key=request.GET.get('key')
        val=request.GET.get('val')
        
        if not key and not val:
            return CustomeResponse('Link is not valid',status.HTTP_400_BAD_REQUEST)

        key=key.encode()
        val=val.encode()
        try:
            cipher_suite = Fernet(key)
            query_param = cipher_suite.decrypt(val).decode()
        except:
            return CustomeResponse('Link is not valid',status.HTTP_400_BAD_REQUEST)

        _=query_param.split('&')
        params=[p.split('=')[1] for p in _]

        company_id=int(params[0])
        user_id=int(params[2])
        role_=str(params[1])

        if not role_.lower() in ['admin','member'] or not User.objects.filter(id=user_id).exists() or not Company.objects.filter(id=company_id).exists():
            return CustomeResponse('Link is invalid.',status.HTTP_406_NOT_ACCEPTABLE)

        if role_.lower() in ['admin','member']:
            if role_.lower() == 'admin':
                role=0
            elif role_.lower() == 'member':
                role=1

        if not InviteRequests.objects.filter(company_id=company_id,user_id=user_id,role=role).exists():
            return CustomeResponse('Link is invalid.',status.HTTP_406_NOT_ACCEPTABLE)

        inviteRequest=InviteRequests.objects.get(company_id=company_id,user_id=user_id,role=role)
        if inviteRequest.is_used:
            return CustomeResponse('Link is aleady used.',status.HTTP_406_NOT_ACCEPTABLE)

        company=Company.objects.get(id=company_id)
        owner_user=company.created_by
        if not CompanySubscription.has_active_plan(company=company):
            return CustomeResponse('Your Company has no active Plan',status.HTTP_406_NOT_ACCEPTABLE)

        current_user_id=request.user.id
        user=User.objects.get(id=user_id)

        if not user_id == current_user_id:
            return CustomeResponse('You are not authorized to accept the request.',status.HTTP_401_UNAUTHORIZED)

        if owner_user.id==user.id:
            return CustomeResponse('Owner it self not allowed to add as member or admin',status.HTTP_406_NOT_ACCEPTABLE)
        
        if UserRole.objects.filter(user=user,company=company).exists():
            return CustomeResponse(f'you are already added to {company.name}.',status.HTTP_406_NOT_ACCEPTABLE)
            
        companySubscription=CompanySubscription.objects.get(company=company,is_active=True)
        current_user=UserRole.get_current_user(company)
        max_users=companySubscription.subscription_plan.max_users

        if not current_user-1<max_users:
            return CustomeResponse("Your Company has Reached max user limit",status.HTTP_406_NOT_ACCEPTABLE)

        try:
            UserRole.objects.create(
                user=user,
                company=company,
                role=role
            )
            print(f'{user} is added as {role_.lower()} to {company.name}.')
            userrole=UserRole.objects.filter(user=user,company=company).last()

            inviteRequest.is_used=True
            inviteRequest.save()                

            # redirect user to home page after accept the link
            return CustomeResponse(f'you are successfully added as {userrole.get_role_display()}.',status.HTTP_200_OK)

        except UserRole as e :
            return CustomeResponse(e,status.HTTP_400_BAD_REQUEST)
        
        
class ListSubscriptionPlan(APIView):
    @try_except()
    def get(self,request):
        serializer=SubscriptionPlanSerializer(SubscriptionPlan.objects.all(),many=True)
        return Response(serializer.data)


class StartSubscriptionPlan(APIView):
    @try_except()
    def post(self,request):
        user=request.user
        serializer=StartSubscriptionPlanSerializer(data=request.data,context={"user":user})
        if serializer.is_valid():
            serializer.save()
            companySubscription=serializer.companySubscription
            return CustomeResponse(f'{companySubscription.subscription_plan.name} Plan is Subscribe Successfully...',
                                status.HTTP_200_OK)
        return CustomeResponse(serializer.errors,status.HTTP_400_BAD_REQUEST)

class CreateCompany(APIView):
    serializer_class=CreateCompanySerializer

    @try_except()
    def post(self,request):
        serializer=self.serializer_class(data=request.data,context={"user":request.user})

        if serializer.is_valid():
            serializer.save()
            company=CompanySerializer(serializer.company).data
            return CustomeResponse(company,status.HTTP_200_OK)
        return CustomeResponse(serializer.errors,status.HTTP_400_BAD_REQUEST)

class UserRegister(APIView):
    permission_classes=[permissions.AllowAny]

    @try_except()
    def post(self,request):
        serializer=UserRegisterSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            user=serializer.user
            
            logging.basicConfig(level=logging.INFO)
            logger = logging.getLogger(__name__)
            logger.info(f'{user.username} Registered Successfully...')
            return CustomeResponse(f'{user.username} Registered Successfully...',status.HTTP_201_CREATED)

        return CustomeResponse(serializer.errors,status.HTTP_400_BAD_REQUEST)


class UserLogin(APIView):
    permission_classes=[permissions.AllowAny]
    serializer_class=UserLoginSerializer
    
    @try_except()
    def post(self,request):
        serializer=self.serializer_class(data=request.data)
        if serializer.is_valid():
            username=serializer.data['username']
            password=serializer.data['password']
            user=authenticate(username=username,password=password)
            if user is not None:
                tokens=get_tokens_for_user(user)

                logging.basicConfig(level=logging.INFO)
                logger = logging.getLogger(__name__)
                logger.info(f'{user.username} is logged in Successfully...')

                return CustomeResponse({'Message':"User Login Successfully...","tokens":tokens},status.HTTP_200_OK)

            return CustomeResponse("Username or Password is Invalid...",status.HTTP_403_FORBIDDEN)
        return CustomeResponse(serializer.errors,status.HTTP_400_BAD_REQUEST)