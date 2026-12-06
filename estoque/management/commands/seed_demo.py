"""Cria contas de teste e dados de demonstração.

Uso: python manage.py seed_demo
"""
from datetime import date, timedelta
from decimal import Decimal

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from estoque.models import Category, Location, Product, StockItem

SENHA_DEMO = 'Demo@12345'

PRODUTOS = [
    # nome, marca, categoria, código, kcal, prot, carb, gord, nutri
    ('Leite integral', 'Marca Exemplo', 'Laticínios', '7891000100103', 61, 3.2, 4.7, 3.3, 'B'),
    ('Arroz branco tipo 1', 'Grão Bom', 'Grãos e cereais', '7891000200202', 360, 7.0, 79.0, 0.6, 'A'),
    ('Feijão carioca', 'Grão Bom', 'Grãos e cereais', '7891000200303', 330, 21.0, 61.0, 1.3, 'A'),
    ('Macarrão espaguete', 'Massa Nobre', 'Massas e farináceos', '7891000300404', 371, 13.0, 75.0, 1.5, 'B'),
    ('Iogurte natural', 'Fazenda Viva', 'Laticínios', '7891000400505', 63, 3.8, 5.0, 3.0, 'B'),
    ('Molho de tomate', 'Sabor da Horta', 'Enlatados e conservas', '7891000500606', 38, 1.4, 7.5, 0.4, 'B'),
    ('Atum em lata', 'Mar Azul', 'Enlatados e conservas', '7891000600707', 116, 26.0, 0.0, 1.0, 'B'),
    ('Biscoito recheado', 'Doce Vida', 'Doces e sobremesas', '7891000700808', 480, 6.0, 70.0, 19.0, 'E'),
    ('Suco de laranja', 'Sol Pleno', 'Bebidas', '7891000800909', 45, 0.7, 10.0, 0.1, 'C'),
    ('Pão de forma', 'Padaria Boa', 'Padaria', '7891000901010', 253, 9.0, 49.0, 3.0, 'C'),
]


class Command(BaseCommand):
    help = 'Cria usuários de teste e dados de demonstração da Despensa Viva.'

    def handle(self, *args, **options):
        hoje = date.today()
        for username, email in (('demo', 'demo@exemplo.com'), ('visitante', 'visitante@exemplo.com')):
            user, criado = User.objects.get_or_create(username=username, defaults={'email': email})
            if criado:
                user.set_password(SENHA_DEMO)
                user.save()

        categorias = {c.name: c for c in Category.objects.all()}
        produtos = []
        for nome, marca, cat, codigo, kcal, prot, carb, gord, nutri in PRODUTOS:
            produto, _ = Product.objects.get_or_create(barcode=codigo, defaults={
                'name': nome, 'brand': marca, 'category': categorias.get(cat),
                'kcal_100g': Decimal(str(kcal)), 'protein_100g': Decimal(str(prot)),
                'carbs_100g': Decimal(str(carb)), 'fat_100g': Decimal(str(gord)),
                'nutriscore': nutri,
            })
            produtos.append(produto)

        demo = User.objects.get(username='demo')
        if StockItem.objects.filter(owner=demo).exists():
            self.stdout.write('Dados de demonstração já existem; nada a fazer.')
        else:
            locais = {n: Location.objects.get_or_create(owner=demo, name=n)[0]
                      for n in ('Geladeira', 'Armário da cozinha', 'Freezer')}
            plano = [
                (0, 'Geladeira', 4, 'un', -3, 6.49),
                (1, 'Armário da cozinha', 5, 'kg', 120, 24.90),
                (2, 'Armário da cozinha', 3, 'kg', 90, 8.50),
                (3, 'Armário da cozinha', 4, 'un', 200, 4.99),
                (4, 'Geladeira', 6, 'un', 4, 2.79),
                (5, 'Armário da cozinha', 3, 'un', 5, 3.49),
                (6, 'Armário da cozinha', 2, 'un', 300, 7.90),
                (7, 'Armário da cozinha', 1, 'un', 20, 3.99),
                (8, 'Geladeira', 1, 'l', 2, 7.50),
                (9, 'Armário da cozinha', 1, 'un', 6, 8.90),
            ]
            for idx, local, qtd, un, dias, preco in plano:
                StockItem.objects.create(
                    owner=demo, product=produtos[idx], location=locais[local],
                    quantity=Decimal(qtd), unit=un, expiry_date=hoje + timedelta(days=dias),
                    purchase_date=hoje - timedelta(days=10), unit_price=Decimal(str(preco)))
            leite = StockItem.objects.get(owner=demo, product=produtos[0])
            leite.registrar_movimento(demo, 'consumo', Decimal('1'))
            leite.registrar_movimento(demo, 'descarte', Decimal('1'), 'vencido')
            self.stdout.write(self.style.SUCCESS('Dados de demonstração criados.'))

        self.stdout.write(f'Contas de teste: demo / {SENHA_DEMO} e visitante / {SENHA_DEMO}')
