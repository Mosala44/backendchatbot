from django.contrib import admin
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from appuno.views import CamionViewSet, DatosViewSet, generar_informe

router = DefaultRouter()
router.register(r'camiones', CamionViewSet, basename='camiones')
router.register(r'datos', DatosViewSet, basename='datos')

urlpatterns = [
    path('admin/', admin.site.urls),

    # Aquí va la URL de tu informe
    path('api/informe/', generar_informe, name='generar_informe'),

    # Luego el router de DRF
    path('api/', include(router.urls)),
]
