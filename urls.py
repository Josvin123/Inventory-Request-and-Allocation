from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ItemViewSet, RequestViewSet, me, dashboard_stats
router = DefaultRouter()
router.register('items', ItemViewSet, basename='item')
router.register('requests', RequestViewSet, basename='request')
urlpatterns = [path('me/', me), path('dashboard/stats/', dashboard_stats), path('', include(router.urls))]
