from django.db import transaction
from django.db.models import Q, Count
from django.shortcuts import get_object_or_404
from rest_framework import viewsets, status, filters
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.exceptions import ValidationError, PermissionDenied
from django_filters.rest_framework import DjangoFilterBackend
from .models import Item, InventoryRequest
from .serializers import ItemSerializer, InventoryRequestSerializer, UserSerializer
from .permissions import IsAdminRole, IsEmployeeRole

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def me(request):
    return Response(UserSerializer(request.user).data)

class ItemViewSet(viewsets.ModelViewSet):
    queryset = Item.objects.all().order_by('name')
    serializer_class = ItemSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['category','is_active']
    search_fields = ['name','category']
    ordering_fields = ['name','available_quantity','created_at']
    def get_permissions(self):
        if self.action in ['list','retrieve']:
            return [IsAuthenticated()]
        return [IsAdminRole()]
    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.user.role != 'admin' and not self.request.user.is_staff:
            qs = qs.filter(is_active=True)
        return qs

class RequestViewSet(viewsets.ModelViewSet):
    serializer_class = InventoryRequestSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status','item']
    search_fields = ['item__name','employee__username','employee__first_name','employee__last_name','purpose']
    ordering_fields = ['created_at','status','quantity']
    http_method_names = ['get','post','head','options']
    def get_queryset(self):
        qs = InventoryRequest.objects.select_related('employee','item').all()
        if self.request.user.role == 'admin' or self.request.user.is_staff:
            employee = self.request.query_params.get('employee')
            if employee: qs = qs.filter(Q(employee__username__icontains=employee)|Q(employee__first_name__icontains=employee)|Q(employee__last_name__icontains=employee))
            return qs
        return qs.filter(employee=self.request.user)
    def get_permissions(self):
        if self.action == 'create': return [IsEmployeeRole()]
        return [IsAuthenticated()]
    def perform_create(self, serializer):
        serializer.save(employee=self.request.user)
    @action(detail=True, methods=['post'], permission_classes=[IsAdminRole])
    def approve(self, request, pk=None):
        with transaction.atomic():
            req = get_object_or_404(InventoryRequest.objects.select_for_update(), pk=pk)
            item = Item.objects.select_for_update().get(pk=req.item_id)
            if req.status != InventoryRequest.Status.PENDING:
                return Response({'detail':'Only pending requests can be approved.'}, status=status.HTTP_400_BAD_REQUEST)
            if not item.is_active:
                return Response({'detail':'Inactive items cannot be approved.'}, status=status.HTTP_400_BAD_REQUEST)
            if item.available_quantity < req.quantity:
                return Response({'detail':'Insufficient stock. Request remains pending.'}, status=status.HTTP_409_CONFLICT)
            item.available_quantity -= req.quantity
            item.save(update_fields=['available_quantity','updated_at'])
            req.status = InventoryRequest.Status.APPROVED
            req.save(update_fields=['status','updated_at'])
        return Response(self.get_serializer(req).data)
    @action(detail=True, methods=['post'], permission_classes=[IsAdminRole])
    def reject(self, request, pk=None):
        with transaction.atomic():
            req = get_object_or_404(InventoryRequest.objects.select_for_update(), pk=pk)
            if req.status != InventoryRequest.Status.PENDING:
                return Response({'detail':'Only pending requests can be rejected.'}, status=status.HTTP_400_BAD_REQUEST)
            req.status = InventoryRequest.Status.REJECTED
            req.save(update_fields=['status','updated_at'])
        return Response(self.get_serializer(req).data)
    @action(detail=True, methods=['post'], permission_classes=[IsEmployeeRole])
    def cancel(self, request, pk=None):
        with transaction.atomic():
            req = get_object_or_404(InventoryRequest.objects.select_for_update(), pk=pk)
            if req.employee_id != request.user.id: raise PermissionDenied('You can cancel only your own requests.')
            if req.status not in [InventoryRequest.Status.PENDING, InventoryRequest.Status.APPROVED]:
                return Response({'detail':'Only pending or approved requests can be cancelled.'}, status=status.HTTP_400_BAD_REQUEST)
            if req.status == InventoryRequest.Status.APPROVED:
                item = Item.objects.select_for_update().get(pk=req.item_id)
                item.available_quantity += req.quantity
                item.save(update_fields=['available_quantity','updated_at'])
            req.status = InventoryRequest.Status.CANCELLED
            req.save(update_fields=['status','updated_at'])
        return Response(self.get_serializer(req).data)

@api_view(['GET'])
@permission_classes([IsAdminRole])
def dashboard_stats(request):
    counts = InventoryRequest.objects.aggregate(total=Count('id'), pending=Count('id',filter=Q(status='Pending')), approved=Count('id',filter=Q(status='Approved')))
    counts['low_stock_items'] = Item.objects.filter(is_active=True, available_quantity__lt=5).count()
    return Response(counts)
