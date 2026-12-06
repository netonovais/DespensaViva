"""
Consultas usadas tanto pelas telas quanto pela API:
- itens do usuário com filtros (busca)
- resumo do relatório
"""
from datetime import date, timedelta

from django.db.models import Q

from .models import DIAS_ALERTA, StockItem, StockMovement


def itens_do_usuario(usuario):
    """Só os itens do usuário logado (cada pessoa vê apenas os seus)."""
    return StockItem.objects.filter(owner=usuario).select_related('product', 'location')


def filtrar_itens(itens, params):
    """Aplica os filtros da busca. 'params' é o request.GET (ou query_params da API)."""
    busca = params.get('search', '').strip()
    if busca:
        itens = itens.filter(Q(product__name__icontains=busca) |
                             Q(product__brand__icontains=busca) |
                             Q(product__barcode__icontains=busca))

    local = params.get('location', '')
    if local.isdigit():
        itens = itens.filter(location_id=int(local))

    categoria = params.get('category', '')
    if categoria.isdigit():
        itens = itens.filter(product__category_id=int(categoria))

    hoje = date.today()
    limite = hoje + timedelta(days=DIAS_ALERTA)
    situacao = params.get('status', '')
    if situacao == 'expired':
        itens = itens.filter(expiry_date__lt=hoje, quantity__gt=0)
    elif situacao == 'expiring':
        itens = itens.filter(expiry_date__gte=hoje, expiry_date__lte=limite, quantity__gt=0)
    elif situacao == 'ok':
        itens = itens.filter(Q(expiry_date__isnull=True) | Q(expiry_date__gt=limite))
    return itens


def vencidos(itens):
    return itens.filter(expiry_date__lt=date.today(), quantity__gt=0)


def a_vencer(itens):
    hoje = date.today()
    return itens.filter(expiry_date__gte=hoje, quantity__gt=0,
                        expiry_date__lte=hoje + timedelta(days=DIAS_ALERTA))


def montar_resumo(usuario, itens):
    """Números do relatório. 'itens' já vem filtrado."""
    valor_total = 0
    por_local = {}
    por_categoria = {}
    for item in itens:
        valor_total += item.total_value
        por_local[item.location.name] = por_local.get(item.location.name, 0) + 1
        categoria = item.product.category.name if item.product.category else 'Sem categoria'
        por_categoria[categoria] = por_categoria.get(categoria, 0) + 1

    descartes = {'vencido': 0, 'estragado': 0, 'outro': 0}
    for mov in StockMovement.objects.filter(user=usuario, kind='descarte'):
        descartes[mov.reason] = descartes.get(mov.reason, 0) + 1

    return {
        'total_items': itens.count(),
        'estimated_value': f'{valor_total:.2f}',
        'expired': vencidos(itens).count(),
        'expiring': a_vencer(itens).count(),
        'by_location': por_local,
        'by_category': por_categoria,
        'discarded_by_reason': descartes,
    }
