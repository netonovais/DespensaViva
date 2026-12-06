"""Testes da API REST."""
from datetime import date, timedelta
from decimal import Decimal
from unittest.mock import patch

from django.contrib.auth.models import User
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase

from estoque.models import Location, Product, StockItem


class ApiTests(APITestCase):
    def setUp(self):
        self.ana = User.objects.create_user('ana', password='Senha@12345')
        self.bia = User.objects.create_user('bia', password='Senha@12345')
        self.token = Token.objects.create(user=self.ana)
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {self.token.key}')
        self.local = Location.objects.create(owner=self.ana, name='Geladeira')
        self.produto = Product.objects.create(name='Leite')

    def item(self, **extra):
        dados = dict(owner=self.ana, product=self.produto, location=self.local,
                     quantity=Decimal('5'), expiry_date=date.today() + timedelta(days=3),
                     unit_price=Decimal('2'))
        dados.update(extra)
        return StockItem.objects.create(**dados)

    def test_sem_token_retorna_401(self):
        self.client.credentials()
        self.assertEqual(self.client.get('/api/v1/items/').status_code, 401)

    def test_gerar_token(self):
        self.client.credentials()
        r = self.client.post('/api/v1/auth/token/', {'username': 'bia', 'password': 'Senha@12345'})
        self.assertEqual(r.status_code, 200)
        self.assertIn('token', r.data)

    def test_token_com_senha_errada_retorna_400(self):
        self.client.credentials()
        r = self.client.post('/api/v1/auth/token/', {'username': 'bia', 'password': 'x'})
        self.assertEqual(r.status_code, 400)

    def test_criar_local_201(self):
        r = self.client.post('/api/v1/locations/', {'name': 'Freezer'})
        self.assertEqual(r.status_code, 201)
        self.assertEqual(Location.objects.get(pk=r.data['id']).owner, self.ana)

    def test_local_de_outro_usuario_retorna_404(self):
        local = Location.objects.create(owner=self.bia, name='Da Bia')
        self.assertEqual(self.client.get(f'/api/v1/locations/{local.pk}/').status_code, 404)

    def test_criar_item_201_e_lista_paginada(self):
        r = self.client.post('/api/v1/items/', {
            'product': self.produto.pk, 'location': self.local.pk, 'quantity': '2', 'unit': 'un'})
        self.assertEqual(r.status_code, 201)
        lista = self.client.get('/api/v1/items/').data
        self.assertEqual(lista['count'], 1)
        self.assertIn('results', lista)

    def test_item_com_dados_invalidos_retorna_400(self):
        r = self.client.post('/api/v1/items/', {
            'product': self.produto.pk, 'location': self.local.pk, 'quantity': '-1'})
        self.assertEqual(r.status_code, 400)
        self.assertIn('quantity', r.data)
        r = self.client.post('/api/v1/items/', {
            'product': self.produto.pk, 'location': self.local.pk, 'quantity': '1',
            'expiry_date': '2030-01-01', 'purchase_date': '2031-01-01'})
        self.assertEqual(r.status_code, 400)
        self.assertIn('expiry_date', r.data)

    def test_item_com_local_de_outro_retorna_400(self):
        local_bia = Location.objects.create(owner=self.bia, name='Da Bia')
        r = self.client.post('/api/v1/items/', {
            'product': self.produto.pk, 'location': local_bia.pk, 'quantity': '1'})
        self.assertEqual(r.status_code, 400)

    def test_filtros_da_lista(self):
        self.item()
        self.item(expiry_date=date.today() - timedelta(days=1))
        self.assertEqual(self.client.get('/api/v1/items/?status=expired').data['count'], 1)
        self.assertEqual(self.client.get('/api/v1/items/?search=leite').data['count'], 2)

    def test_movimento_201_e_saldo_insuficiente_400(self):
        item = self.item(quantity=Decimal('2'))
        r = self.client.post(f'/api/v1/items/{item.pk}/movements/', {'kind': 'consumo', 'quantity': '1'})
        self.assertEqual(r.status_code, 201)
        r = self.client.post(f'/api/v1/items/{item.pk}/movements/', {'kind': 'consumo', 'quantity': '5'})
        self.assertEqual(r.status_code, 400)

    def test_descarte_sem_motivo_400(self):
        item = self.item()
        r = self.client.post(f'/api/v1/items/{item.pk}/movements/', {'kind': 'descarte', 'quantity': '1'})
        self.assertEqual(r.status_code, 400)

    def test_excluir_item_204(self):
        item = self.item()
        self.assertEqual(self.client.delete(f'/api/v1/items/{item.pk}/').status_code, 204)

    def test_resumo(self):
        self.item(quantity=Decimal('2'))
        r = self.client.get('/api/v1/reports/summary/')
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data['total_items'], 1)
        self.assertEqual(r.data['estimated_value'], '4.00')

    def test_lookup_codigo_invalido_400(self):
        self.assertEqual(self.client.get('/api/v1/products/lookup/abc/').status_code, 400)

    @patch('api.views.buscar_por_codigo', return_value=(None, 'indisponivel'))
    def test_lookup_servico_fora_503(self, _):
        self.assertEqual(self.client.get('/api/v1/products/lookup/7891000100103/').status_code, 503)

    @patch('api.views.buscar_por_codigo', return_value=(None, 'nao_encontrado'))
    def test_lookup_nao_encontrado_404(self, _):
        self.assertEqual(self.client.get('/api/v1/products/lookup/7891000100103/').status_code, 404)

    def test_swagger_e_schema(self):
        self.client.credentials()
        self.assertEqual(self.client.get('/api/schema/').status_code, 200)

    def test_expiring_lista_vencidos_e_a_vencer(self):
        self.item(expiry_date=date.today() - timedelta(days=1))
        self.item(expiry_date=date.today() + timedelta(days=3))
        self.item(expiry_date=date.today() + timedelta(days=60))
        r = self.client.get('/api/v1/items/expiring/?days=7')
        self.assertEqual(len(r.data), 2)
        self.assertEqual(self.client.get('/api/v1/items/expiring/?days=x').status_code, 400)

    def test_historico_de_movimentos(self):
        item = self.item()
        self.client.post(f'/api/v1/items/{item.pk}/movements/', {'kind': 'consumo', 'quantity': '1'})
        self.assertEqual(len(self.client.get(f'/api/v1/items/{item.pk}/movements/').data), 1)
