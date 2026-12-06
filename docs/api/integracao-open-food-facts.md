# Integração com a Open Food Facts

**API consumida:** Open Food Facts (base pública de produtos alimentícios) — `GET https://world.openfoodfacts.org/api/v2/product/{codigo}`.
Não exige chave de acesso para leitura. Pede identificação da aplicação por `User-Agent` e tem limite de cerca de 15 consultas por minuto por IP.

## Onde está no sistema

| O quê | Onde |
| --- | --- |
| Código da integração | `estoque/openfoodfacts.py` (função `buscar_por_codigo`) |
| Tela do site | **Produtos → Buscar por código de barras** (`/produtos/buscar/`) |
| Rota da API própria | `GET /api/v1/products/lookup/{codigo}/` |
| Identificação enviada | variável de ambiente `OFF_USER_AGENT` |

## Fluxo

1. Valida o código (somente dígitos, 8 a 14).
2. Procura o código na tabela `product` (catálogo local). Se achar, devolve — **não chama a API externa**.
3. Senão, faz `GET` na Open Food Facts com timeout de 5 segundos.
4. Se encontrou, grava no catálogo (`source = openfoodfacts`) os campos: nome, marca, Nutri-Score, energia, proteínas, carboidratos e gorduras (por 100 g).

O catálogo local funciona como cache: a mesma consulta não é repetida, o que reduz o uso do limite da API externa.

## Tratamento de falhas

| Situação | Resultado no site | Resposta da API própria |
| --- | --- | --- |
| Código inválido | Mensagem "Código inválido" (sem chamar a API externa) | 400 |
| Produto não existe na base externa | Mensagem sugerindo cadastro manual | 404 |
| Timeout, sem internet, erro 5xx ou 429 da base externa | Mensagem "indisponível", o sistema segue funcionando | 503 |

## Limites e decisões

- Não há limite próprio de consultas à base externa além do cache local; o limite de 300 requisições/min por usuário da API protege o sistema.
- Nem todo produto brasileiro existe na base: o cadastro manual continua disponível.
