from django.urls import path
from .views import *

urlpatterns = [

    # User Registration and Login
    path('auth/register', UserRegister.as_view(),name='UserRegister'),
    path('auth/login', UserLogin.as_view(),name='UserLogin'),
    
    # Create Company
    path('company', CreateCompany.as_view(),name='CreateCompany'),
    
    # Subscribe to a Plan
    path('subscription/list', ListSubscriptionPlan.as_view(),name='SubscriptionPlans'),
    path('subscription/start', StartSubscriptionPlan.as_view(),name='SubscriptionPlans'),
    
    # invite members
    path('generate_invite_link', GenerateInviteLink.as_view(),name='GenerateInviteLink'),
    path('invite_accept', InviteAccept.as_view(),name='InviteAccept'),
    
    # module
    path('modules', ModuleView.as_view(),name='modules'),
    path('module_access', ModuleAccess.as_view(),name='module_access'),

    path('check_cron',CheckCron.as_view())
]
