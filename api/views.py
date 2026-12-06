"""
API REST. Todas as rotas exigem o cabeçalho  Authorization: Token <token>
(configurado em settings.py). Rotas em api/urls.py.
"""
from datetime import date, timedelta

from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import status, viewsets
from rest_framework.authtoken.views import ObtainAuthToken
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from estoque import consultas
from estoque.models import Category, Location, Product, StockItem
from estoque.openfoodfacts import buscar_por_codigo

from .serializers import (CategoriaSerializer, ItemSerializer, LocalSerializer,
                          MovimentoSerializer, ProdutoSerializer)


class TokenView(ObtainAuthToken):
    """POST {username, password} -> {token}. Não exige token (é quem o gera)."""
    authentication_classes = []
    permission_classes = []


class CategoriaViewSet(viewsets.ReadOnlyModelViewSet):
    """Categorias (somente leitura)."""
    queryset = Category.objects.all()
    serializer_class = CategoriaSerializer


class LocalViewSet(viewsets.ModelViewSet):
    """CRUD de locais. Cada usuário enxerga apenas os seus."""
    serializer_class = LocalSerializer

    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):  # geração da documentação
            return Location.objects.none()
        return Location.objects.filter(owner=self.request.user)

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class ProdutoViewSet(viewsets.ModelViewSet):
    """CRUD de produtos (catálogo compartilhado). Busca: ?search=leite"""
    serializer_class = ProdutoSerializer

    def get_queryset(self):
        produtos = Product.objects.all()
        busca = self.request.query_params.get('search', '').strip()
        if busca:
            produtos = produtos.filter(name__icontains=busca)
        return produtos


class ItemViewSet(viewsets.ModelViewSet):
    """CRUD de itens. Filtros: ?search= &location= &category= &status=expired|expiring|ok"""
    serializer_class = ItemSerializer

    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):  # geração da documentação
            return StockItem.objects.none()
        itens = consultas.itens_do_usuario(self.request.user)
        return consultas.filtrar_itens(itens, self.request.query_params)

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    @extend_schema(responses=ItemSerializer(many=True))
    @action(detail=False, methods=['get'])
    def expiring(self, request):
        """GET /items/expiring/?days=7 -> itens vencidos ou que vencem em até N dias."""
        dias = request.query_params.get('days', '7')
        if not dias.isdigit() or int(dias) > 365:
            return Response({'days': ['Informe um número de 0 a 365.']}, status=400)
        limite = date.today() + timedelta(days=int(dias))
        itens = self.get_queryset().filter(expiry_date__lte=limite, quantity__gt=0)
        return Response(ItemSerializer(itens, many=True).data)

    @extend_schema(request=MovimentoSerializer, responses={201: MovimentoSerializer})
    @action(detail=True, methods=['get', 'post'])
    def movements(self, request, pk=None):
        """GET /items/{id}/movements/ -> histórico. POST -> registra consumo ou descarte."""
        item = self.get_object()
        if request.method == 'GET':
            return Response(MovimentoSerializer(item.movements.all(), many=True).data)
        serializer = MovimentoSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        dados = serializer.validated_data
        try:
            mov = item.registrar_movimento(request.user, dados['kind'], dados['quantity'],
                                           dados.get('reason', ''))
        except ValueError as erro:
            return Response({'quantity': [str(erro)]}, status=status.HTTP_400_BAD_REQUEST)
        return Response(MovimentoSerializer(mov).data, status=status.HTTP_201_CREATED)


class ResumoView(APIView):
    """GET /reports/summary/ -> números do relatório (aceita os mesmos filtros de /items/)."""

    @extend_schema(responses={200: dict})
    def get(self, request):
        itens = consultas.filtrar_itens(consultas.itens_do_usuario(request.user),
                                        request.query_params)
        return Response(consultas.montar_resumo(request.user, itens))


class BuscaCodigoView(APIView):
    """GET /lookup/{codigo}/ -> consulta a Open Food Facts (API externa)."""

    @extend_schema(parameters=[OpenApiParameter('codigo', str, OpenApiParameter.PATH)],
                   responses={200: ProdutoSerializer})
    def get(self, request, codigo):
        produto, erro = buscar_por_codigo(codigo)
        if erro == 'invalido':
            return Response({'detail': 'Código de barras inválido (8 a 14 números).'}, status=400)
        if erro == 'nao_encontrado':
            return Response({'detail': 'Produto não encontrado.'}, status=404)
        if erro == 'indisponivel':
            return Response({'detail': 'Serviço externo indisponível.'}, status=503)
        return Response(ProdutoSerializer(produto).data)
