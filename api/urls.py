from django.urls import path
from rest_framework.routers import DefaultRouter

from . import views

# O router cria sozinho as rotas de listar/criar/ver/editar/excluir de cada viewset
router = DefaultRouter()
router.register('categories', views.CategoriaViewSet, basename='categoria')
router.register('locations', views.LocalViewSet, basename='local')
router.register('products', views.ProdutoViewSet, basename='produto')
router.register('items', views.ItemViewSet, basename='item')

urlpatterns = [
    path('auth/token/', views.TokenView.as_view(), name='api-token'),
    path('reports/summary/', views.ResumoView.as_view(), name='api-resumo'),
    path('products/lookup/<str:codigo>/', views.BuscaCodigoView.as_view(), name='api-busca'),
] + router.urls
