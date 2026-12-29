"""Run with: python manage.py shell < create_demo_users.py"""
from core.models import User, Item
admin, created = User.objects.get_or_create(username='admin', defaults={'email':'admin@example.com','role':'admin','is_staff':True,'is_superuser':True})
if created: admin.set_password('Admin@123'); admin.save()
else:
    admin.role='admin'; admin.is_staff=True; admin.is_superuser=True; admin.save()
employee, created = User.objects.get_or_create(username='employee', defaults={'email':'employee@example.com','first_name':'Demo','last_name':'Employee','role':'employee'})
if created: employee.set_password('Employee@123'); employee.save()
for name, category, qty in [('Laptop','Electronics',10),('Wireless Mouse','Electronics',25),('Notebook','Stationery',4),('Pen Pack','Stationery',30),('Headset','Electronics',8)]:
    Item.objects.get_or_create(name=name, defaults={'category':category,'available_quantity':qty,'is_active':True})
print('Demo data ready. admin / Admin@123 and employee / Employee@123')
