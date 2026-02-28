from .models import CompanySubscription
import datetime
    
def my_scheduled_job():
    print("Cron Job is working...")
    
    allCompanySubscription=CompanySubscription.objects.filter(is_active=True)()
    today=datetime.datetime.today().date()
    for sub in allCompanySubscription:
            print('end_date',sub.end_date)
            if today == sub.end_date and sub.is_active:
                sub.is_active=False
                sub.save()
                print(f'Subscription of {sub.company.name} is expired.')

# from cron import CronJobBase, Schedule
# from .models import MyModel
 
# class MyCronJob(CronJobBase):
#     RUN_EVERY_MINS = 0.2  # every hour
 
#     schedule = Schedule(run_every_mins=RUN_EVERY_MINS)
#     code = 'mainApp.my_cron_job'  # unique code
 
#     def do(self):
#         # Your task here
#         print("Running cron job.")

# mainApp.cron.py.my_scheduled_job
# /home/emp-0064/Public/Team Tasks/task_drf/SaaS Subscription/mainApp/cron.py