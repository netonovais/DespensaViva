"""
Telas do site. Cada função recebe o pedido (request) e devolve uma página.

Padrão que se repete em quase todas:
  1. @login_required                -> só entra quem está logado
  2. busca os dados do usuário      -> get_object_or_404(..., owner=request.user)
  3. se for POST: valida o formulário e salva; senão mostra o formulário vazio
  4. render(request, 'arquivo.html', {dados})
"""
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db.models import ProtectedError
from django.shortcuts import get_object_or_404, redirect, render

from . import consultas
from .forms import CadastroForm, ItemForm, LocalForm, MovimentoForm, ProdutoForm
from .models import Category, Location, Product
from .openfoodfacts import buscar_por_codigo


# ---------------------------------------------------------------- conta
def cadastro(request):
    form = CadastroForm(request.POST or None)
    if form.is_valid():
        usuario = form.save()
        login(request, usuario)           # já entra logado
        messages.success(request, 'Conta criada! Comece cadastrando um local.')
        return redirect('dashboard')
    return render(request, 'cadastro.html', {'form': form})


# ------------------------------------------------------------ dashboard
@login_required
def dashboard(request):
    itens = consultas.itens_do_usuario(request.user)
    contexto = {
        'total': itens.count(),
        'vencidos': consultas.vencidos(itens),
        'a_vencer': consultas.a_vencer(itens),
    }
    return render(request, 'dashboard.html', contexto)


# --------------------------------------------------------------- locais
@login_required
def locais(request):
    lista = Location.objects.filter(owner=request.user)
    return render(request, 'locais.html', {'locais': lista})


@login_required
def local_form(request, pk=None):
    """Serve para criar (pk=None) e para editar (pk=id)."""
    local = get_object_or_404(Location, pk=pk, owner=request.user) if pk else None
    form = LocalForm(request.POST or None, instance=local)
    if form.is_valid():
        novo = form.save(commit=False)
        novo.owner = request.user         # o dono é sempre quem está logado
        novo.save()
        messages.success(request, 'Local salvo.')
        return redirect('locais')
    return render(request, 'form.html', {'form': form, 'titulo': 'Local', 'voltar': 'locais'})


@login_required
def local_excluir(request, pk):
    local = get_object_or_404(Location, pk=pk, owner=request.user)
    if request.method == 'POST':
        try:
            local.delete()
            messages.success(request, 'Local excluído.')
        except ProtectedError:            # o local ainda tem itens
            messages.error(request, 'Não é possível excluir: há itens neste local.')
        return redirect('locais')
    return render(request, 'confirmar_exclusao.html',
                  {'objeto': local, 'voltar': 'locais'})


# ------------------------------------------------------------- produtos
@login_required
def produtos(request):
    lista = Product.objects.select_related('category')
    busca = request.GET.get('search', '').strip()
    if busca:
        lista = lista.filter(name__icontains=busca)
    return render(request, 'produtos.html', {'produtos': lista, 'busca': busca})


@login_required
def produto_form(request, pk=None):
    produto = get_object_or_404(Product, pk=pk) if pk else None
    form = ProdutoForm(request.POST or None, instance=produto)
    if form.is_valid():
        form.save()
        messages.success(request, 'Produto salvo.')
        return redirect('produtos')
    return render(request, 'form.html', {'form': form, 'titulo': 'Produto', 'voltar': 'produtos'})


@login_required
def produto_excluir(request, pk):
    produto = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        try:
            produto.delete()
            messages.success(request, 'Produto excluído.')
        except ProtectedError:
            messages.error(request, 'Não é possível excluir: o produto está em algum item.')
        return redirect('produtos')
    return render(request, 'confirmar_exclusao.html', {'objeto': produto, 'voltar': 'produtos'})


@login_required
def produto_buscar(request):
    """Consulta a Open Food Facts pelo código de barras (API externa)."""
    produto, erro = None, None
    codigo = request.GET.get('codigo', '')
    if codigo:
        produto, erro = buscar_por_codigo(codigo)
    mensagens_erro = {
        'invalido': 'Código inválido: use de 8 a 14 números.',
        'nao_encontrado': 'Produto não encontrado na Open Food Facts. Cadastre manualmente.',
        'indisponivel': 'A Open Food Facts está indisponível agora. Tente de novo ou cadastre manualmente.',
    }
    return render(request, 'produto_buscar.html', {
        'codigo': codigo, 'produto': produto, 'erro': mensagens_erro.get(erro)})


# ---------------------------------------------------------------- itens
@login_required
def itens(request):
    lista = consultas.filtrar_itens(consultas.itens_do_usuario(request.user), request.GET)
    return render(request, 'itens.html', {
        'itens': lista,
        'locais': Location.objects.filter(owner=request.user),
        'categorias': Category.objects.all(),
        'filtros': request.GET,           # para o formulário lembrar o que foi digitado
    })


@login_required
def item_form(request, pk=None):
    item = get_object_or_404(consultas.itens_do_usuario(request.user), pk=pk) if pk else None
    form = ItemForm(request.POST or None, instance=item, usuario=request.user)
    if form.is_valid():
        novo = form.save(commit=False)
        novo.owner = request.user
        novo.save()
        messages.success(request, 'Item salvo.')
        return redirect('item_detalhe', pk=novo.pk)
    return render(request, 'form.html', {'form': form, 'titulo': 'Item', 'voltar': 'itens'})


@login_required
def item_detalhe(request, pk):
    """Mostra o item e, na mesma página, o formulário de consumo/descarte."""
    item = get_object_or_404(consultas.itens_do_usuario(request.user), pk=pk)
    form = MovimentoForm(request.POST or None)
    if form.is_valid():
        try:
            item.registrar_movimento(request.user, form.cleaned_data['kind'],
                                     form.cleaned_data['quantity'], form.cleaned_data['reason'])
            messages.success(request, 'Movimentação registrada.')
            return redirect('item_detalhe', pk=item.pk)
        except ValueError as erro:
            form.add_error('quantity', str(erro))
    return render(request, 'item_detalhe.html', {
        'item': item, 'form': form, 'movimentos': item.movements.all()})


@login_required
def item_excluir(request, pk):
    item = get_object_or_404(consultas.itens_do_usuario(request.user), pk=pk)
    if request.method == 'POST':
        item.delete()
        messages.success(request, 'Item excluído.')
        return redirect('itens')
    return render(request, 'confirmar_exclusao.html', {'objeto': item, 'voltar': 'itens'})


# ------------------------------------------------------------ relatório
@login_required
def relatorio(request):
    """Relatório na tela. Para imprimir/salvar em PDF: botão 'Imprimir' (window.print)."""
    lista = consultas.filtrar_itens(consultas.itens_do_usuario(request.user), request.GET)
    resumo = consultas.montar_resumo(request.user, lista)
    return render(request, 'relatorio.html', {
        'itens': lista, 'resumo': resumo,
        'locais': Location.objects.filter(owner=request.user),
        'categorias': Category.objects.all(),
        'filtros': request.GET,
    })
