"""
Serializers: convertem model <-> JSON e validam os dados recebidos na API.
"""
from rest_framework import serializers

from estoque.models import Category, Location, Product, StockItem, StockMovement


class CategoriaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name']


class LocalSerializer(serializers.ModelSerializer):
    class Meta:
        model = Location
        fields = ['id', 'name']


class ProdutoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = ['id', 'barcode', 'name', 'brand', 'category', 'nutriscore',
                  'kcal_100g', 'protein_100g', 'carbs_100g', 'fat_100g', 'source']
        read_only_fields = ['source']


class ItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    location_name = serializers.CharField(source='location.name', read_only=True)
    status = serializers.CharField(read_only=True)  # vem da property do model

    class Meta:
        model = StockItem
        fields = ['id', 'product', 'product_name', 'location', 'location_name', 'quantity',
                  'unit', 'expiry_date', 'purchase_date', 'unit_price', 'notes', 'status']

    def validate_location(self, local):
        # só pode usar um local que seja do próprio usuário
        if local.owner != self.context['request'].user:
            raise serializers.ValidationError('Local inválido.')
        return local

    def validate(self, dados):
        validade = dados.get('expiry_date')
        compra = dados.get('purchase_date')
        if validade and compra and validade < compra:
            raise serializers.ValidationError(
                {'expiry_date': 'A validade não pode ser anterior à compra.'})
        return dados


class MovimentoSerializer(serializers.ModelSerializer):
    class Meta:
        model = StockMovement
        fields = ['id', 'kind', 'quantity', 'reason', 'created_at']
        read_only_fields = ['created_at']

    def validate(self, dados):
        if dados['quantity'] <= 0:
            raise serializers.ValidationError({'quantity': 'A quantidade deve ser maior que zero.'})
        if dados['kind'] == 'descarte' and not dados.get('reason'):
            raise serializers.ValidationError({'reason': 'Informe o motivo do descarte.'})
        return dados
