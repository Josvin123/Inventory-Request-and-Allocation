from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Item, InventoryRequest
@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (('Application role', {'fields': ('role',)}),)
    list_display = ('username','email','role','is_staff')
admin.site.register(Item)
admin.site.register(InventoryRequest)
