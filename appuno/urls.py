from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import CamionViewSet, DatosViewSet, generar_informe

router = DefaultRouter()
router.register(r'camiones', CamionViewSet, basename='camiones')
router.register(r'datos', DatosViewSet, basename='datos')

urlpatterns = [
    path('', include(router.urls)),
    path('api/informe/', generar_informe, name='generar_informe')
]
