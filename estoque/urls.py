from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

# path('endereço/', função, name='apelido')  -> o apelido é usado nos templates:  {% url 'apelido' %}
urlpatterns = [
    # conta
    path('entrar/', auth_views.LoginView.as_view(template_name='login.html'), name='login'),
    path('sair/', auth_views.LogoutView.as_view(), name='logout'),
    path('cadastro/', views.cadastro, name='cadastro'),

    # início
    path('', views.dashboard, name='dashboard'),

    # locais
    path('locais/', views.locais, name='locais'),
    path('locais/novo/', views.local_form, name='local_novo'),
    path('locais/<int:pk>/editar/', views.local_form, name='local_editar'),
    path('locais/<int:pk>/excluir/', views.local_excluir, name='local_excluir'),

    # produtos
    path('produtos/', views.produtos, name='produtos'),
    path('produtos/novo/', views.produto_form, name='produto_novo'),
    path('produtos/buscar/', views.produto_buscar, name='produto_buscar'),
    path('produtos/<int:pk>/editar/', views.produto_form, name='produto_editar'),
    path('produtos/<int:pk>/excluir/', views.produto_excluir, name='produto_excluir'),

    # itens do estoque
    path('itens/', views.itens, name='itens'),
    path('itens/novo/', views.item_form, name='item_novo'),
    path('itens/<int:pk>/', views.item_detalhe, name='item_detalhe'),
    path('itens/<int:pk>/editar/', views.item_form, name='item_editar'),
    path('itens/<int:pk>/excluir/', views.item_excluir, name='item_excluir'),

    # relatório
    path('relatorio/', views.relatorio, name='relatorio'),
]
