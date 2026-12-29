from rest_framework import serializers
from .models import User, Item, InventoryRequest

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id','username','first_name','last_name','email','role']

class ItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = Item
        fields = ['id','name','category','available_quantity','is_active','created_at','updated_at']
        read_only_fields = ['created_at','updated_at']
    def validate_available_quantity(self, value):
        if value < 0: raise serializers.ValidationError('Available quantity cannot be negative.')
        return value

class InventoryRequestSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source='employee.get_full_name', read_only=True)
    employee_username = serializers.CharField(source='employee.username', read_only=True)
    item_name = serializers.CharField(source='item.name', read_only=True)
    item_category = serializers.CharField(source='item.category', read_only=True)
    class Meta:
        model = InventoryRequest
        fields = ['id','employee','employee_name','employee_username','item','item_name','item_category','quantity','purpose','status','created_at','updated_at']
        read_only_fields = ['employee','status','created_at','updated_at']
    def validate_quantity(self, value):
        if isinstance(value, bool) or value <= 0: raise serializers.ValidationError('Quantity must be a positive whole number.')
        return value
    def validate(self, attrs):
        item = attrs.get('item')
        if item and not item.is_active: raise serializers.ValidationError({'item':'Inactive items cannot be requested.'})
        if item and attrs.get('quantity', 0) > item.available_quantity:
            raise serializers.ValidationError({'quantity':'Requested quantity exceeds current available stock.'})
        return attrs
