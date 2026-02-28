from django.contrib.auth.models import User
from django.contrib import admin
from .models import *

# Register your models here.
class ModuleAdmin(admin.ModelAdmin):
    list_display=['id','name']
admin.site.register(Module,ModuleAdmin)

class CompanyAdmin(admin.ModelAdmin):
    list_display=['name','id','created_by']
admin.site.register(Company,CompanyAdmin)

class SubscriptionPlanAdmin(admin.ModelAdmin):
    list_display=['name','price_per_month','max_users']
admin.site.register(SubscriptionPlan,SubscriptionPlanAdmin)

class CompanySubscriptionAdmin(admin.ModelAdmin):
    list_display=['company','subscription_plan','is_active','start_date','end_date']
admin.site.register(CompanySubscription,CompanySubscriptionAdmin)

class UserRoleAdmin(admin.ModelAdmin):
    list_display=['company','user','role']
admin.site.register(UserRole,UserRoleAdmin)

admin.site.register(InviteRequests)