"""
Integração com a API Open Food Facts (https://world.openfoodfacts.org).

Fluxo: o usuário informa o código de barras -> procuramos primeiro no nosso
catálogo (tabela product) -> se não achar, perguntamos à Open Food Facts ->
se achar, gravamos o produto no catálogo (assim a próxima consulta nem sai
da nossa aplicação, o que também evita estourar o limite da API externa).
"""
import requests
from django.conf import settings

from .models import Product

URL = 'https://world.openfoodfacts.org/api/v2/product/{codigo}'


def buscar_por_codigo(codigo):
    """Devolve (produto, erro).

    erro pode ser: None, 'invalido', 'nao_encontrado' ou 'indisponivel'.
    """
    codigo = codigo.strip()
    if not (codigo.isdigit() and 8 <= len(codigo) <= 14):
        return None, 'invalido'

    # 1) catálogo local
    produto = Product.objects.filter(barcode=codigo).first()
    if produto:
        return produto, None

    # 2) API externa (timeout de 5 segundos para não travar a tela)
    try:
        resposta = requests.get(
            URL.format(codigo=codigo),
            headers={'User-Agent': settings.OFF_USER_AGENT},
            timeout=5,
        )
    except requests.RequestException:        # sem internet, timeout, etc.
        return None, 'indisponivel'

    if resposta.status_code == 404:
        return None, 'nao_encontrado'
    if resposta.status_code != 200:          # 429 (limite), 5xx (erro deles)
        return None, 'indisponivel'

    dados = resposta.json()
    if dados.get('status') == 0:
        return None, 'nao_encontrado'
    info = dados.get('product', {})
    nutrientes = info.get('nutriments', {})

    # 3) grava no catálogo local, aproveitando só os campos que usamos
    nutriscore = (info.get('nutriscore_grade') or '').upper()
    produto = Product.objects.create(
        barcode=codigo,
        name=(info.get('product_name') or f'Produto {codigo}')[:200],
        brand=(info.get('brands') or '').split(',')[0].strip()[:120],
        nutriscore=nutriscore if nutriscore in list('ABCDE') else '',
        kcal_100g=nutrientes.get('energy-kcal_100g'),
        protein_100g=nutrientes.get('proteins_100g'),
        carbs_100g=nutrientes.get('carbohydrates_100g'),
        fat_100g=nutrientes.get('fat_100g'),
        source='openfoodfacts',
    )
    return produto, None
