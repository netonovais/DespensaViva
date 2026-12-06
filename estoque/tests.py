"""Testes do site (telas, regras e integração com a Open Food Facts)."""
from datetime import date, timedelta
from decimal import Decimal
from unittest.mock import MagicMock, patch

import requests
from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Category, Location, Product, StockItem
from .openfoodfacts import buscar_por_codigo


def criar_item(usuario, dias=10, quantidade=5, nome='Leite'):
    produto = Product.objects.create(name=nome)
    local = Location.objects.get_or_create(owner=usuario, name='Geladeira')[0]
    return StockItem.objects.create(
        owner=usuario, product=produto, location=local, quantity=Decimal(quantidade),
        expiry_date=date.today() + timedelta(days=dias), unit_price=Decimal('2.00'))


class BaseTeste(TestCase):
    def setUp(self):
        self.ana = User.objects.create_user('ana', password='Senha@12345')
        self.bia = User.objects.create_user('bia', password='Senha@12345')
        self.client.login(username='ana', password='Senha@12345')


class ModelTests(BaseTeste):
    def test_status_vencido_a_vencer_e_em_dia(self):
        self.assertEqual(criar_item(self.ana, dias=-1).status, 'expired')
        self.assertEqual(criar_item(self.ana, dias=3).status, 'expiring')
        self.assertEqual(criar_item(self.ana, dias=30).status, 'ok')

    def test_consumo_diminui_saldo_e_grava_historico(self):
        item = criar_item(self.ana, quantidade=5)
        item.registrar_movimento(self.ana, 'consumo', Decimal('2'))
        item.refresh_from_db()
        self.assertEqual(item.quantity, Decimal('3'))
        self.assertEqual(item.movements.count(), 1)

    def test_consumo_maior_que_saldo_e_recusado(self):
        item = criar_item(self.ana, quantidade=1)
        with self.assertRaises(ValueError):
            item.registrar_movimento(self.ana, 'consumo', Decimal('2'))
        item.refresh_from_db()
        self.assertEqual(item.quantity, Decimal('1'))

    def test_categorias_iniciais_existem(self):
        self.assertTrue(Category.objects.filter(name='Laticínios').exists())

    def test_barcode_vazio_vira_nulo(self):
        Product.objects.create(name='A', barcode='')
        Product.objects.create(name='B', barcode='')  # não pode dar erro de unicidade
        self.assertEqual(Product.objects.filter(barcode__isnull=True).count(), 2)


class AcessoTests(BaseTeste):
    def test_anonimo_e_enviado_para_login(self):
        self.client.logout()
        resposta = self.client.get(reverse('itens'))
        self.assertRedirects(resposta, '/entrar/?next=/itens/')

    def test_cadastro_cria_usuario_e_loga(self):
        self.client.logout()
        resposta = self.client.post(reverse('cadastro'), {
            'username': 'novo', 'email': 'n@e.com',
            'password1': 'Senha@12345', 'password2': 'Senha@12345'})
        self.assertRedirects(resposta, reverse('dashboard'))
        self.assertTrue(User.objects.filter(username='novo').exists())

    def test_usuario_nao_ve_item_de_outro(self):
        item = criar_item(self.bia)
        self.assertEqual(self.client.get(reverse('item_detalhe', args=[item.pk])).status_code, 404)
        self.assertEqual(self.client.get(reverse('itens')).context['itens'].count(), 0)


class LocalTests(BaseTeste):
    def test_criar_local(self):
        self.client.post(reverse('local_novo'), {'name': 'Freezer'})
        self.assertTrue(Location.objects.filter(owner=self.ana, name='Freezer').exists())

    def test_nome_vazio_e_recusado(self):
        resposta = self.client.post(reverse('local_novo'), {'name': ''})
        self.assertEqual(resposta.status_code, 200)
        self.assertFalse(Location.objects.exists())

    def test_nao_exclui_local_com_itens(self):
        item = criar_item(self.ana)
        self.client.post(reverse('local_excluir', args=[item.location.pk]))
        self.assertTrue(Location.objects.filter(pk=item.location.pk).exists())


class ItemTests(BaseTeste):
    def dados(self, **extra):
        produto = Product.objects.create(name='Arroz')
        local = Location.objects.create(owner=self.ana, name='Armário')
        base = {'product': produto.pk, 'location': local.pk, 'quantity': '2', 'unit': 'kg',
                'expiry_date': '31/12/2030', 'purchase_date': '01/01/2030'}
        base.update(extra)
        return base

    def test_criar_item_com_data_brasileira(self):
        self.client.post(reverse('item_novo'), self.dados())
        item = StockItem.objects.get()
        self.assertEqual(item.expiry_date, date(2030, 12, 31))

    def test_validade_anterior_a_compra_e_recusada(self):
        resposta = self.client.post(reverse('item_novo'), self.dados(expiry_date='01/01/2029'))
        self.assertEqual(resposta.status_code, 200)
        self.assertFalse(StockItem.objects.exists())

    def test_quantidade_negativa_e_recusada(self):
        self.client.post(reverse('item_novo'), self.dados(quantity='-1'))
        self.assertFalse(StockItem.objects.exists())

    def test_nao_pode_usar_local_de_outro_usuario(self):
        local_bia = Location.objects.create(owner=self.bia, name='Da Bia')
        self.client.post(reverse('item_novo'), self.dados(location=local_bia.pk))
        self.assertFalse(StockItem.objects.exists())

    def test_busca_por_nome(self):
        criar_item(self.ana, nome='Leite integral')
        criar_item(self.ana, nome='Feijão')
        resposta = self.client.get(reverse('itens'), {'search': 'leite'})
        self.assertEqual(resposta.context['itens'].count(), 1)

    def test_filtro_vencidos(self):
        criar_item(self.ana, dias=-2)
        criar_item(self.ana, dias=30, nome='Outro')
        resposta = self.client.get(reverse('itens'), {'status': 'expired'})
        self.assertEqual(resposta.context['itens'].count(), 1)

    def test_consumo_pela_tela(self):
        item = criar_item(self.ana, quantidade=5)
        self.client.post(reverse('item_detalhe', args=[item.pk]), {'kind': 'consumo', 'quantity': '2'})
        item.refresh_from_db()
        self.assertEqual(item.quantity, Decimal('3'))

    def test_descarte_exige_motivo(self):
        item = criar_item(self.ana, quantidade=5)
        self.client.post(reverse('item_detalhe', args=[item.pk]), {'kind': 'descarte', 'quantity': '1'})
        item.refresh_from_db()
        self.assertEqual(item.quantity, Decimal('5'))


class RelatorioTests(BaseTeste):
    def test_resumo(self):
        criar_item(self.ana, dias=-1, quantidade=2)   # vencido, vale 4,00
        criar_item(self.ana, dias=3, quantidade=1, nome='B')
        resposta = self.client.get(reverse('relatorio'))
        resumo = resposta.context['resumo']
        self.assertEqual(resumo['total_items'], 2)
        self.assertEqual(resumo['expired'], 1)
        self.assertEqual(resumo['expiring'], 1)
        self.assertEqual(resumo['estimated_value'], '6.00')


class OpenFoodFactsTests(BaseTeste):
    def resposta(self, status=200, json=None):
        r = MagicMock(status_code=status)
        r.json.return_value = json or {}
        return r

    def test_codigo_invalido_nao_chama_api(self):
        with patch('estoque.openfoodfacts.requests.get') as get:
            self.assertEqual(buscar_por_codigo('abc'), (None, 'invalido'))
            get.assert_not_called()

    @patch('estoque.openfoodfacts.requests.get')
    def test_encontra_e_grava_no_catalogo(self, get):
        get.return_value = self.resposta(json={'status': 1, 'product': {
            'product_name': 'Leite', 'brands': 'Marca X, Y', 'nutriscore_grade': 'b',
            'nutriments': {'energy-kcal_100g': 61}}})
        produto, erro = buscar_por_codigo('7891000100103')
        self.assertIsNone(erro)
        self.assertEqual((produto.name, produto.brand, produto.nutriscore), ('Leite', 'Marca X', 'B'))
        self.assertEqual(produto.source, 'openfoodfacts')

    @patch('estoque.openfoodfacts.requests.get')
    def test_segunda_consulta_usa_catalogo_local(self, get):
        Product.objects.create(name='Já existe', barcode='7891000100103')
        produto, _ = buscar_por_codigo('7891000100103')
        self.assertEqual(produto.name, 'Já existe')
        get.assert_not_called()

    @patch('estoque.openfoodfacts.requests.get')
    def test_nao_encontrado(self, get):
        get.return_value = self.resposta(status=404)
        self.assertEqual(buscar_por_codigo('7891000100103'), (None, 'nao_encontrado'))

    @patch('estoque.openfoodfacts.requests.get', side_effect=requests.Timeout)
    def test_api_fora_do_ar(self, get):
        self.assertEqual(buscar_por_codigo('7891000100103'), (None, 'indisponivel'))

    @patch('estoque.openfoodfacts.requests.get', side_effect=requests.Timeout)
    def test_tela_mostra_erro_amigavel(self, get):
        resposta = self.client.get(reverse('produto_buscar'), {'codigo': '7891000100103'})
        self.assertContains(resposta, 'indisponível')
