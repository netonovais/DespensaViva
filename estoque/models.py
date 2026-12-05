"""
Modelos (tabelas) do sistema.

Location   -> onde o item é guardado (geladeira, armário...). Pertence a um usuário.
Category   -> categoria do produto (laticínios, grãos...). Igual para todos.
Product    -> produto do catálogo (cadastro manual ou vindo da Open Food Facts).
StockItem  -> um item guardado: produto + local + quantidade + validade.
StockMovement -> histórico de consumo/descarte de um item.
"""
from datetime import date, timedelta
from decimal import Decimal

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models, transaction

DIAS_ALERTA = 7  # um item "a vencer" vence em até 7 dias

UNIDADES = [('un', 'Unidade'), ('kg', 'Quilograma'), ('g', 'Grama'),
            ('l', 'Litro'), ('ml', 'Mililitro')]


class Location(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    name = models.CharField('Nome', max_length=80)

    class Meta:
        db_table = 'location'
        ordering = ['name']

    def __str__(self):
        return self.name


class Category(models.Model):
    name = models.CharField('Nome', max_length=80, unique=True)

    class Meta:
        db_table = 'category'
        ordering = ['name']

    def __str__(self):
        return self.name


class Product(models.Model):
    barcode = models.CharField('Código de barras', max_length=14, unique=True,
                               null=True, blank=True)
    name = models.CharField('Nome', max_length=200)
    brand = models.CharField('Marca', max_length=120, blank=True)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True,
                                 verbose_name='Categoria')
    nutriscore = models.CharField('Nutri-Score', max_length=1, blank=True,
                                  choices=[(letra, letra) for letra in 'ABCDE'])
    kcal_100g = models.DecimalField('Energia (kcal/100 g)', max_digits=7, decimal_places=2,
                                    null=True, blank=True)
    protein_100g = models.DecimalField('Proteínas (g/100 g)', max_digits=7, decimal_places=2,
                                       null=True, blank=True)
    carbs_100g = models.DecimalField('Carboidratos (g/100 g)', max_digits=7, decimal_places=2,
                                     null=True, blank=True)
    fat_100g = models.DecimalField('Gorduras (g/100 g)', max_digits=7, decimal_places=2,
                                   null=True, blank=True)
    source = models.CharField('Origem', max_length=20, default='manual',
                              choices=[('manual', 'Manual'), ('openfoodfacts', 'Open Food Facts')])

    class Meta:
        db_table = 'product'
        ordering = ['name']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        # código de barras vazio vira NULL (senão dois produtos "sem código" dariam erro de unicidade)
        if not self.barcode:
            self.barcode = None
        super().save(*args, **kwargs)


class StockItem(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.PROTECT, verbose_name='Produto')
    location = models.ForeignKey(Location, on_delete=models.PROTECT, verbose_name='Local')
    quantity = models.DecimalField('Quantidade', max_digits=10, decimal_places=3,
                                   validators=[MinValueValidator(0)])
    unit = models.CharField('Unidade', max_length=10, choices=UNIDADES, default='un')
    expiry_date = models.DateField('Validade', null=True, blank=True)
    purchase_date = models.DateField('Data de compra', null=True, blank=True)
    unit_price = models.DecimalField('Preço unitário (R$)', max_digits=10, decimal_places=2,
                                     null=True, blank=True, validators=[MinValueValidator(0)])
    notes = models.TextField('Observações', blank=True)

    class Meta:
        db_table = 'stock_item'
        ordering = ['expiry_date', 'id']

    def __str__(self):
        return f'{self.product.name} ({self.quantity} {self.unit})'

    def clean(self):
        # regra: a validade não pode ser anterior à data de compra
        if self.expiry_date and self.purchase_date and self.expiry_date < self.purchase_date:
            raise ValidationError({'expiry_date': 'A validade não pode ser anterior à compra.'})

    @property
    def status(self):
        """'expired' (vencido), 'expiring' (a vencer) ou 'ok'."""
        if self.expiry_date is None:
            return 'ok'
        hoje = date.today()
        if self.expiry_date < hoje:
            return 'expired'
        if self.expiry_date <= hoje + timedelta(days=DIAS_ALERTA):
            return 'expiring'
        return 'ok'

    @property
    def status_label(self):
        return {'expired': 'Vencido', 'expiring': 'A vencer', 'ok': 'Em dia'}[self.status]

    @property
    def days_to_expiry(self):
        if self.expiry_date is None:
            return None
        return (self.expiry_date - date.today()).days

    @property
    def total_value(self):
        if self.unit_price is None:
            return Decimal('0')
        return self.unit_price * self.quantity

    def registrar_movimento(self, usuario, tipo, quantidade, motivo=''):
        """Baixa de estoque: tipo 'consumo' ou 'descarte'.

        Diminui a quantidade do item e grava o histórico. Se a quantidade
        pedida for maior que o saldo, levanta ValueError.
        """
        if quantidade > self.quantity:
            raise ValueError(f'Quantidade maior que o saldo disponível ({self.quantity}).')
        with transaction.atomic():  # ou grava as duas coisas, ou nenhuma
            self.quantity -= quantidade
            self.save()
            return StockMovement.objects.create(
                stock_item=self, user=usuario, kind=tipo, quantity=quantidade,
                reason=motivo if tipo == 'descarte' else '')


class StockMovement(models.Model):
    stock_item = models.ForeignKey(StockItem, on_delete=models.CASCADE, related_name='movements')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    kind = models.CharField('Tipo', max_length=10,
                            choices=[('consumo', 'Consumo'), ('descarte', 'Descarte')])
    quantity = models.DecimalField('Quantidade', max_digits=10, decimal_places=3)
    reason = models.CharField('Motivo', max_length=20, blank=True,
                              choices=[('vencido', 'Vencido'), ('estragado', 'Estragado'),
                                       ('outro', 'Outro')])
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'stock_movement'
        ordering = ['-created_at', '-id']
