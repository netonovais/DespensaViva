# Guia da API — Despensa Viva

URL-base: `http://127.0.0.1:8000/api/v1/`

| Documentação | Endereço |
| --- | --- |
| Swagger UI (testar pelo navegador) | `/api/docs/` |
| Esquema OpenAPI | `/api/schema/` (cópia em [`openapi.yaml`](openapi.yaml)) |

## Autenticação

Todas as rotas, exceto `POST /auth/token/`, exigem o cabeçalho `Authorization: Token <token>`.

```bash
curl -X POST http://127.0.0.1:8000/api/v1/auth/token/ \
  -d "username=demo" -d "password=Demo@12345"
# {"token": "ab12..."}
```

No Swagger: botão **Authorize** → informar `Token ab12...`.

## Limites e convenções

- **Limite de uso:** 300 requisições por minuto por usuário; acima disso a API responde `429`.
- **Paginação:** listas devolvem `count`, `next`, `previous` e `results`. Padrão 20 por página; `?page=2`; `?page_size=50` (máximo 100).
- **Isolamento:** locais e itens são sempre do usuário do token; o de outra pessoa responde `404`.
- **Formato de data:** `AAAA-MM-DD` (ex.: `2026-12-31`). Quantidades aceitam até 3 casas decimais.
- **Consulta por código de barras:** usa a Open Food Facts (ver [integração](integracao-open-food-facts.md)); produtos já no catálogo local não vão à API externa.

## Códigos HTTP

| Código | Quando |
| --- | --- |
| 200 | Consulta ou atualização bem-sucedida |
| 201 | Registro criado |
| 204 | Registro excluído |
| 400 | Dados inválidos (corpo traz os campos com erro) ou parâmetro inválido |
| 401 | Token ausente ou inválido |
| 404 | Registro inexistente (ou de outro usuário) |
| 429 | Limite de requisições excedido |
| 503 | Open Food Facts indisponível |

## Rotas

| Método | Rota | Descrição | Parâmetros |
| --- | --- | --- | --- |
| POST | `/auth/token/` | Gera o token | corpo: `username`, `password` |
| GET | `/categories/` | Lista categorias (somente leitura) | — |
| GET, POST | `/locations/` | Lista / cria locais | corpo: `name` |
| GET, PUT, PATCH, DELETE | `/locations/{id}/` | Detalha / altera / exclui | — |
| GET, POST | `/products/` | Lista / cria produtos | query: `search`; corpo: `name`, `barcode`, `brand`, `category`, `nutriscore`, `kcal_100g`... |
| GET, PUT, PATCH, DELETE | `/products/{id}/` | Detalha / altera / exclui | — |
| GET | `/products/lookup/{codigo}/` | Consulta por código de barras | `codigo`: 8 a 14 dígitos |
| GET, POST | `/items/` | Lista (com filtros) / cria itens | query: `search`, `location`, `category`, `status` (`expired`, `expiring`, `ok`), `page`, `page_size` |
| GET, PUT, PATCH, DELETE | `/items/{id}/` | Detalha / altera / exclui | — |
| GET | `/items/expiring/` | Vencidos e a vencer | query: `days` (padrão 7, máx. 365) |
| GET, POST | `/items/{id}/movements/` | Histórico / registra consumo ou descarte | corpo: `kind` (`consumo`/`descarte`), `quantity`, `reason` (obrigatório no descarte: `vencido`, `estragado`, `outro`) |
| GET | `/reports/summary/` | Indicadores consolidados | mesmos filtros de `/items/` |

## Exemplos

**Criar item** — `POST /items/`

```json
{ "product": 1, "location": 2, "quantity": "3", "unit": "un",
  "expiry_date": "2026-12-31", "purchase_date": "2026-11-20", "unit_price": "4.50" }
```

Resposta `201`:

```json
{ "id": 11, "product": 1, "product_name": "Leite integral", "location": 2,
  "location_name": "Geladeira", "quantity": "3.000", "unit": "un",
  "expiry_date": "2026-12-31", "purchase_date": "2026-11-20", "unit_price": "4.50",
  "notes": "", "status": "ok" }
```

**Erro de validação** — `400`:

```json
{ "expiry_date": ["A validade não pode ser anterior à compra."] }
```

**Registrar consumo** — `POST /items/11/movements/` com `{"kind": "consumo", "quantity": "1"}` → `201`.
Quantidade maior que o saldo → `400` com `{"quantity": ["Quantidade maior que o saldo disponível (3.000)."]}`.

**Resumo** — `GET /reports/summary/` → `200`:

```json
{ "total_items": 10, "estimated_value": "182.35", "expired": 1, "expiring": 4,
  "by_location": {"Geladeira": 3, "Armário da cozinha": 7},
  "by_category": {"Laticínios": 2, "Grãos e cereais": 2},
  "discarded_by_reason": {"vencido": 1, "estragado": 0, "outro": 0} }
```
