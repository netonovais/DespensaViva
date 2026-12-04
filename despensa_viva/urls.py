from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

urlpatterns = [
    path('admin/', admin.site.urls),

    # API REST: /api/v1/...
    path('api/v1/', include('api.urls')),
    # Documentação da API: esquema OpenAPI e Swagger
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),

    # Site (todas as telas ficam em estoque/urls.py)
    path('', include('estoque.urls')),
]
