# Testes — Despensa Viva

## Testes automatizados

```bash
python manage.py test
```

Resultado atual: 45 testes, todos aprovados. A Open Food Facts é simulada nos testes (nenhuma chamada real).

| Arquivo | O que cobre |
| --- | --- |
| `estoque/tests.py` | Situação do item (vencido/a vencer/em dia), consumo e saldo, login obrigatório, cadastro, isolamento entre usuários, CRUD de local e item, validações (data, quantidade, local alheio), busca e filtros, relatório, integração com a Open Food Facts (sucesso, cache, 404, fora do ar) |
| `api/tests.py` | Token, 401, CRUD, isolamento (404), 400 de validação, filtros, paginação, movimentações, vencimentos, resumo, 503/404 do lookup, esquema OpenAPI |

## Roteiro manual

Preparação: `python manage.py migrate` e `python manage.py seed_demo`; entrar com `demo` / `Demo@12345`.

| # | Passo | Resultado esperado |
| --- | --- | --- |
| 1 | Abrir o sistema sem login | Redireciona para a tela de entrar |
| 2 | Cadastrar nova conta | Entra logado no painel |
| 3 | Sair e entrar como `demo` | Painel com itens a vencer e vencidos |
| 4 | Locais → Novo local "Despensa" | Aparece na lista |
| 5 | Locais → Novo local com nome vazio | Erro de validação no formulário |
| 6 | Itens → Novo item (datas no formato dd/mm/aaaa) | Item criado e tela de detalhe aberta |
| 7 | Novo item com validade anterior à compra | Erro "A validade não pode ser anterior à compra." |
| 8 | Item → Registrar consumo de 1 unidade | Saldo diminui e entra no histórico |
| 9 | Registrar consumo maior que o saldo | Erro de quantidade |
| 10 | Registrar descarte sem motivo | Erro "Informe o motivo" |
| 11 | Itens → buscar "leite", filtrar por situação "Vencidos" | Lista filtrada |
| 12 | Produtos → Buscar por código de barras (ex.: 7891000100103) | Produto do catálogo local é exibido |
| 13 | Código de barras inválido ("abc") | Mensagem de código inválido |
| 14 | Relatório → aplicar filtro → Imprimir / salvar PDF | Indicadores e lista filtrada; impressão sem menus |
| 15 | Locais → excluir local com itens | Mensagem de que não é possível excluir |
| 16 | Entrar como `visitante` | Não vê os itens do `demo` |
| 17 | `/api/docs/` → obter token em `/auth/token/` → Authorize → `GET /items/` | 200 com lista paginada |
| 18 | `GET /items/` sem token | 401 |
