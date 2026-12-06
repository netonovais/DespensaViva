# Despensa Viva

[![Status](https://img.shields.io/badge/status-Fase_2_conclu%C3%ADda-brightgreen)]()
[![Versão](https://img.shields.io/badge/vers%C3%A3o-1.0.0-blue)]()
[![Licença](https://img.shields.io/badge/licen%C3%A7a-acad%C3%AAmica-lightgrey)]()

**Instituição:** CEUB  
**Curso:** Análise e Desenvolvimento de Sistemas  
**Disciplina:** Desenvolvimento Web  
**Turma / Semestre:** Turma A / 2026.2  
**Professor:** Felippe Pires Ferreira  
**Status do projeto:** Fase 2 (implementação)

---

## Sumário

- [1. Descrição do projeto](#1-descrição-do-projeto)
- [2. Funcionalidades](#2-funcionalidades)
- [3. Demonstração](#3-demonstração)
- [4. Tecnologias utilizadas](#4-tecnologias-utilizadas)
- [5. Arquitetura](#5-arquitetura)
- [6. Organização dos diretórios](#6-organização-dos-diretórios)
- [7. Participantes](#7-participantes)
- [8. Como executar](#8-como-executar)
- [9. Configuração](#9-configuração)
- [10. Testes](#10-testes)
- [11. Uso de inteligência artificial](#11-uso-de-inteligência-artificial)
- [12. Contribuição e fluxo de trabalho](#12-contribuição-e-fluxo-de-trabalho)
- [13. Histórico de versões](#13-histórico-de-versões)
- [14. Limitações e próximos passos](#14-limitações-e-próximos-passos)
- [15. Licença, referências e contato](#15-licença-referências-e-contato)

---

## 1. Descrição do projeto

Famílias e pessoas que moram sozinhas costumam controlar os alimentos de forma informal, sem registro do que existe, onde está guardado ou quando vence. O resultado são compras repetidas, produtos esquecidos no fundo do armário e desperdício por vencimento, com impacto no orçamento doméstico e no meio ambiente.

A Despensa Viva é uma aplicação web que centraliza o estoque doméstico. O morador cadastra locais de armazenamento (geladeira, armário etc.), produtos e itens com quantidade e validade, registra consumo e descarte, e acompanha alertas de itens vencidos ou a vencer. Um relatório consolida os indicadores da despensa, com exportação em CSV e versão para impressão.

Para tornar o cadastro rápido, o sistema consome a API pública Open Food Facts: ao informar o código de barras, nome, marca, Nutri-Score e dados nutricionais são preenchidos automaticamente. Uma API REST própria permite que terceiros consultem e alterem os dados do estoque.

### Objetivos

- **Objetivo geral:** desenvolver uma aplicação web que reduza o desperdício de alimentos domésticos por meio do controle de estoque e de validades.
- **Objetivos específicos:**
  - permitir cadastro e autenticação de usuários, com isolamento dos dados de cada um;
  - cadastrar, consultar, alterar e excluir locais, produtos e itens de estoque;
  - preencher dados de produtos a partir do código de barras (API externa);
  - alertar sobre itens vencidos e a vencer;
  - gerar relatório consolidado, exportável e imprimível;
  - expor uma API REST documentada.

### Público-alvo

- Moradores de residências (famílias, estudantes, repúblicas)
- Pessoas que desejam organizar compras e reduzir desperdício

---

## 2. Funcionalidades

| Funcionalidade | Descrição | Status |
| --- | --- | --- |
| Autenticação (RF01) | Cadastro, login e logout de usuários | Implementada |
| Locais (RF02) | CRUD de locais de armazenamento, isolados por usuário | Implementada |
| Categorias (RF03) | Categorias iniciais e inclusão de novas | Implementada |
| Produtos (RF04) | CRUD do catálogo de produtos | Implementada |
| Consulta por código de barras (RF05) | Preenchimento automático via Open Food Facts | Implementada |
| Itens de estoque (RF06) | CRUD de itens com quantidade, validade e preço | Implementada |
| Consumo e descarte (RF07) | Baixa de estoque com histórico de movimentações | Implementada |
| Busca e filtros (RF08) | Busca por nome, marca, código, categoria, local e situação | Implementada |
| Painel de alertas (RF09) | Itens vencidos e a vencer em 7 dias | Implementada |
| Relatório (RF10) | Indicadores consolidados, exportação CSV e impressão | Implementada |
| API REST (RF11) | API v1 com token, filtros, paginação e OpenAPI/Swagger | Implementada |

### Requisitos não funcionais

- **Desempenho:** consultas com `select_related`, paginação nas listas e timeout de 5 s na API externa.
- **Segurança:** senhas com hash do Django; proteção CSRF; consultas sempre filtradas pelo dono do registro; segredos em variáveis de ambiente; limite de requisições na API; neutralização de fórmulas no CSV.
- **Usabilidade:** interface responsiva (Bootstrap) para desktop e celular, com identidade visual própria.

---

## 3. Demonstração

| Login | Painel |
| --- | --- |
| ![Login](images/tela-login.png) | ![Painel](images/tela-painel.png) |

| Tela | Descrição |
| --- | --- |
| Login e cadastro | Acesso ao sistema com usuário e senha |
| Painel | Totais da despensa e alertas de itens vencidos e a vencer |
| Itens | Lista com busca e filtros por local, categoria e situação |
| Movimentação | Registro de consumo, descarte e entrada, com saldo e histórico |
| Código de barras | Consulta ao catálogo local e à Open Food Facts |
| Relatório | Indicadores, exportação em CSV e versão para impressão |

![Itens](images/tela-itens.png)

![Relatório](images/tela-relatorio.png)

Versão para celular:

<img src="images/tela-mobile.png" alt="Painel no celular" width="260">

---

## 4. Tecnologias utilizadas

| Camada | Tecnologia | Versão |
| --- | --- | --- |
| Linguagem | Python | 3.12+ |
| Frontend | Django Templates, HTML, CSS, Bootstrap | 5.3 |
| Backend | Django, Django REST Framework, drf-spectacular | 6.1 / 3.18 / 0.30 |
| Banco de dados | SQLite (desenvolvimento) e PostgreSQL (opcional) | 3 / 16 |
| Testes | Django `TestCase` e `APITestCase` | — |
| Outras ferramentas | Git, GitHub, requests, python-dotenv | — |

---

## 5. Arquitetura

A solução é um monolito Django modular. Páginas HTML renderizadas no servidor e uma API REST JSON compartilham os mesmos models e regras de negócio. Um módulo de integração isola a comunicação com a Open Food Facts, e os produtos consultados ficam salvos no catálogo local (cache).

```text
[Morador] → [Templates + Bootstrap] ┐
                                    ├→ [Apps Django: accounts | inventory | reports | api] → [SQLite / PostgreSQL]
[Terceiro] → [API REST /api/v1/]  ──┘                         │
                                                              └→ [integrations] → [Open Food Facts]
```

| App | Responsabilidade |
| --- | --- |
| `accounts` | Cadastro, login e logout |
| `inventory` | Models, formulários, telas de locais, categorias, produtos e itens; regras de estoque (`services.py`) |
| `reports` | Indicadores consolidados, tela, CSV e impressão |
| `integrations` | Cliente da Open Food Facts (cache, limites, timeout) |
| `api` | Serializers, ViewSets, rotas e documentação OpenAPI |

**Decisões relevantes:**

- Monolito modular, pela simplicidade operacional e pelo reuso de regras entre web e API (`inventory/services.py`, `inventory/queries.py`, `reports/summary.py`).
- `Product` funciona como cache da API externa, reduzindo chamadas e mantendo o sistema operando se a API cair.
- Isolamento por usuário: toda consulta filtra os registros do dono autenticado; acesso a registro alheio retorna 404.
- Autenticação da API por token (`rest_framework.authtoken`), conforme o contrato definido na Fase 1.

### Endpoints principais

URL-base: `/api/v1/`. Autenticação: `Authorization: Token <token>`.

| Método | Rota | Descrição |
| --- | --- | --- |
| `POST` | `/auth/token/` | Obtém o token de acesso |
| `GET` `POST` | `/locations/` | Lista / cria locais |
| `GET` `POST` | `/products/` | Lista / cria produtos |
| `GET` | `/products/lookup/{barcode}/` | Consulta por código de barras (local e Open Food Facts) |
| `GET` `POST` | `/items/` | Lista (com filtros) / cria itens |
| `GET` `PUT` `PATCH` `DELETE` | `/items/{id}/` | Obtém / atualiza / remove um item |
| `GET` | `/items/expiring/?days=7` | Itens vencidos ou a vencer |
| `GET` `POST` | `/items/{id}/movements/` | Histórico / registra consumo ou descarte |
| `GET` | `/reports/summary/` | Indicadores consolidados |

Documentação completa:

- Swagger UI: `/api/docs/` · Redoc: `/api/redoc/` · Esquema: `/api/schema/`
- Guia com exemplos: [`docs/api/guia-da-api.md`](docs/api/guia-da-api.md)
- Esquema OpenAPI exportado: [`docs/api/openapi.yaml`](docs/api/openapi.yaml)
- Integração externa: [`docs/api/integracao-open-food-facts.md`](docs/api/integracao-open-food-facts.md)

---

## 6. Organização dos diretórios

```text
.
├── manage.py
├── requirements.txt              # Dependências
├── .env.example                  # Modelo de variáveis de ambiente
├── .gitignore
├── despensa_viva/                # Configuração do projeto (settings, urls, wsgi)
├── accounts/                     # Autenticação
├── inventory/                    # Locais, categorias, produtos, itens e movimentações
│   ├── migrations/
│   └── management/commands/seed_demo.py   # Dados de demonstração
├── reports/                      # Relatórios
├── integrations/                 # Cliente da Open Food Facts
├── api/                          # API REST
├── templates/                    # Templates HTML (base, accounts, inventory, reports)
├── static/                       # CSS, logotipo e Bootstrap
├── images/                       # Capturas de tela
└── docs/
    ├── modelagem/                # Casos de uso, classes, ER e modelo lógico (PDF)
    ├── api/                      # Contrato, guia, OpenAPI e integração externa
    └── testes/                   # Roteiro de teste manual
```

Os testes automatizados ficam em `tests.py` de cada app (`inventory`, `integrations`, `api`).

---

## 7. Participantes

| Nome | Matrícula | Função no projeto |
| --- | --- | --- |
| José Neto | 22502693 | Back-end e API, integração externa, infraestrutura |
| Matheus Covre | 22504913 | Front-end e templates, relatórios, testes e identidade visual |

**Professor responsável:** Felippe Pires Ferreira

---

## 8. Como executar

### Pré-requisitos

- Git
- Python 3.12 ou superior

### Instalação e execução

```bash
# 1. Clonar o repositório
git clone https://github.com/netonovais/DespensaViva.git
cd DespensaViva

# 2. Criar e ativar o ambiente virtual
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate

# 3. Instalar dependências
pip install -r requirements.txt

# 4. Configurar variáveis de ambiente (opcional para uso local)
cp .env.example .env        # no Windows: copy .env.example .env

# 5. Criar o banco, categorias iniciais e dados de demonstração
python manage.py migrate
python manage.py seed_demo

# 6. Executar a aplicação
python manage.py runserver
```

**Acesso local:** http://127.0.0.1:8000/

**Contas de teste** (criadas por `seed_demo`): `demo` / `Demo@12345` (com dados) e `visitante` / `Demo@12345` (vazia). O painel administrativo fica em `/admin/` e exige um superusuário (`python manage.py createsuperuser`).

### Execução em produção (resumo)

Para publicar, defina `DJANGO_DEBUG=False`, uma `DJANGO_SECRET_KEY` própria, `DJANGO_ALLOWED_HOSTS` e `CSRF_TRUSTED_ORIGINS` restritivos e, se desejado, PostgreSQL (`DB_ENGINE=postgresql`). Com `DEBUG=False` os cookies de sessão e CSRF passam a exigir HTTPS.

---

## 9. Configuração

Variáveis lidas do ambiente (ou do arquivo `.env`, não versionado). Veja `.env.example`.

| Variável | Obrigatória | Descrição | Exemplo |
| --- | --- | --- | --- |
| `DJANGO_SECRET_KEY` | Em produção | Chave secreta do Django | `[gerar localmente]` |
| `DJANGO_DEBUG` | Não (padrão `True`) | Modo de depuração | `False` |
| `DJANGO_ALLOWED_HOSTS` | Em produção | Hosts permitidos, separados por vírgula | `127.0.0.1,localhost` |
| `CSRF_TRUSTED_ORIGINS` | Em produção | Origens confiáveis (HTTPS) | `https://exemplo.com` |
| `DB_ENGINE` | Não (padrão SQLite) | `postgresql` para usar PostgreSQL | `postgresql` |
| `DB_NAME` `DB_USER` `DB_PASSWORD` `DB_HOST` `DB_PORT` | Com PostgreSQL | Dados de conexão | — |
| `OFF_BASE_URL` | Não | Endereço da Open Food Facts | `https://world.openfoodfacts.org` |
| `OFF_USER_AGENT` | Recomendada | Identificação da aplicação junto à API | `DespensaViva/1.0 (email)` |
| `OFF_TIMEOUT_SECONDS` | Não | Timeout das chamadas | `5` |
| `OFF_MAX_REQUESTS_PER_MINUTE` | Não | Limite global por minuto | `10` |
| `OFF_MAX_REQUESTS_PER_USER_PER_MINUTE` | Não | Limite por usuário por minuto | `5` |

Credenciais reais devem ficar apenas no arquivo `.env` (não versionado). A Open Food Facts não exige chave de acesso para leitura.

---

## 10. Testes

```bash
python manage.py test
```

| Tipo | Ferramenta | O que verifica |
| --- | --- | --- |
| Unitários | Django `TestCase` | Regras de estoque, situação dos itens, validações |
| Integração | Django `TestCase` / `APITestCase` | Telas, isolamento entre usuários, API (status, filtros, paginação), cliente externo com respostas simuladas |
| Manuais | Roteiro em [`docs/testes/roteiro-teste-manual.md`](docs/testes/roteiro-teste-manual.md) | Fluxos principais da interface e da API pelo Swagger |

**Resultado atual:** 56 testes, todos aprovados.

---

## 11. Uso de inteligência artificial

**Houve uso de IA neste projeto?** Sim

- **Ferramentas utilizadas:** Claude Code
- **Finalidade:** elaboração do rascunho da documentação da Fase 1, revisão gramatical, formatação de texto, padronização visual dos documentos, ajuda na codificação (quando necessário), refinamento do frontend e recursos adicionais do sistema e apoio à documentação técnica
- **O que NÃO foi delegado à IA:** modelagem do sistema, codificação da base do sistema, definição da solução, execução dos testes, revisão da documentação

---

## 12. Contribuição e fluxo de trabalho

### Commits

Mensagens curtas, no imperativo:

- `feat: adiciona cadastro de itens`
- `fix: corrige validação de data`
- `docs: atualiza instruções de execução`

### Passos

1. Implementar e testar localmente (`python manage.py test`).
2. Enviar as alterações para a branch `main`, com commits de ambos os integrantes.

---

## 13. Histórico de versões

| Versão | Data | Descrição |
| --- | --- | --- |
| `0.0.1` | 2026-10-03 | Estrutura inicial do repositório e documentação da Fase 1 |
| `1.0.0` | 2026-11-25 | Fase 2: aplicação Django, integração com Open Food Facts, API REST, relatórios e testes |

---

## 14. Limitações e próximos passos

### Problemas conhecidos

- A leitura de código de barras pela câmera, notificações por e-mail/push e o compartilhamento de despensa entre usuários estão fora do escopo.
- Nem todo produto brasileiro existe na base da Open Food Facts; nesses casos o cadastro é manual.
- O limite de consultas à API externa usa o cache do Django em memória (por processo); para vários processos, configurar um cache compartilhado.
- O catálogo de produtos é compartilhado entre usuários.

### Roadmap

- [x] Documentação e arquitetura (Fase 1)
- [x] Projeto Django, models, migrations e autenticação
- [x] CRUD, busca, painel de alertas e identidade visual
- [x] Integração com a Open Food Facts
- [x] API REST e documentação OpenAPI
- [x] Relatório com exportação CSV e impressão
- [x] Testes automatizados

---

## 15. Licença, referências e contato

**Licença:** uso exclusivamente acadêmico.

### Documentação complementar

- Casos de uso (diagrama + especificações): [`docs/modelagem/casos-de-uso/especificacoes-casos-de-uso.pdf`](docs/modelagem/casos-de-uso/especificacoes-casos-de-uso.pdf)
- Diagrama de classes: [`docs/modelagem/classes/diagrama-de-classes.pdf`](docs/modelagem/classes/diagrama-de-classes.pdf)
- Modelo conceitual (ER): [`docs/modelagem/banco-de-dados/diagrama-er.pdf`](docs/modelagem/banco-de-dados/diagrama-er.pdf)
- Modelo lógico: [`docs/modelagem/banco-de-dados/modelo-logico.pdf`](docs/modelagem/banco-de-dados/modelo-logico.pdf)
- API: [`docs/api/guia-da-api.md`](docs/api/guia-da-api.md) · [`docs/api/openapi.yaml`](docs/api/openapi.yaml)
- Integração externa: [`docs/api/integracao-open-food-facts.md`](docs/api/integracao-open-food-facts.md)
- Testes: [`docs/testes/roteiro-teste-manual.md`](docs/testes/roteiro-teste-manual.md)

### Referências

- Open Food Facts. API Documentation. https://openfoodfacts.github.io/openfoodfacts-server/api/
- Django Software Foundation. Django Documentation. https://docs.djangoproject.com/
- Django REST Framework. https://www.django-rest-framework.org/
- drf-spectacular. https://drf-spectacular.readthedocs.io/
- Bootstrap. https://getbootstrap.com/

### Contato

Dúvidas sobre o projeto: e-mail institucional (José Neto): netonovais@sempreceub.com

**Agradecimentos:** Professor Felippe Pires Ferreira
