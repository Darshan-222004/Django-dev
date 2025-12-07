from django.urls import path, include
from rest_framework.routers import DefaultRouter
from parents.views import ParentViewSet, QRCodeSessionViewSet

# Create router and register viewsets
router = DefaultRouter()
router.register(r'parents', ParentViewSet, basename='parent')
router.register(r'qr-codes', QRCodeSessionViewSet, basename='qr-code')

app_name = 'api'

urlpatterns = [
    path('', include(router.urls)),
]
