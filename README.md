# Arara Python SDK

[![PyPI](https://img.shields.io/pypi/v/ararahq-sdk)](https://pypi.org/project/ararahq-sdk/)
[![Python](https://img.shields.io/badge/Python-3.8%2B-blue)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)
[![Docs](https://img.shields.io/badge/Docs-docs.ararahq.com-orange)](https://docs.ararahq.com)

SDK oficial da [AraraHQ](https://ararahq.com) para Python: envio de WhatsApp, templates, campanhas, contatos, conversas, números, opt-outs, smart links e carteira, com chamadas síncronas e assíncronas.

AraraHQ: WhatsApp para empresas brasileiras, com atendimento em equipe com IA, campanhas para a base e sistemas conectados pela API.

## Instalação

```bash
pip install ararahq-sdk
```

Requer Python 3.8 ou superior.

## Autenticação

Autenticação por API key (`Bearer ara_live_...`), criada no painel da Arara. Sem chave no construtor, o SDK lê `ARARA_API_KEY`. Não há chave nem modo de teste: todo envio é real.

```bash
export ARARA_API_KEY="ara_live_..."
```

Algumas áreas exigem chave com permissão **ADMIN**: `contacts`, `conversations`, `wallet` e `auth.me()`. Com chave sem essa permissão a API responde 403 sem envelope e o SDK levanta `AraraForbiddenError` (a chave é válida, só não tem permissão). Só uma pessoa logada altera a recarga automática: a API recusa essa escrita a chaves de API (`403 DASHBOARD_ONLY`). Altere pelo painel. Chave inválida, revogada ou expirada responde 401 (`AraraAuthError`).

## Uso rápido

```python
from arara_api_sdk import AraraClient
from arara_api_sdk.models.message import SendMessageRequest

with AraraClient() as client:
    response = client.messages.send(
        SendMessageRequest(
            receiver="+5511987654321",
            template_name="pedido_enviado",
            template_variables=["Ana"],
        ),
        idempotency_key="pedido-4521",
    )
    print(response.id, response.status, response.cost)
```

`receiver` aceita `whatsapp:+5511...`, `+5511...` ou só dígitos. `cost` e `times` podem vir `None` (mensagem agendada ou ainda na fila), assim como `id`.

Assíncrono:

```python
import asyncio
from arara_api_sdk import AraraClient
from arara_api_sdk.models.message import SendMessageRequest

async def main():
    async with AraraClient() as client:
        response = await client.messages.send_async(
            SendMessageRequest(receiver="+5511987654321", body="Oi!")
        )
        print(response.id)

asyncio.run(main())
```

Além de template e texto, `send` aceita `interactive`, `location`, `reaction`, `charge` e os canais `sms` e `email`:

```python
client.messages.send(SendMessageRequest(receiver="+5511987654321", channel="sms", body="Seu código é 1234"))
client.messages.send(
    SendMessageRequest(
        receiver="cliente@example.com",
        channel="email",
        subject="Pedido enviado",
        html="<p>Saiu para entrega.</p>",
    )
)
```

Fora template, o envio por WhatsApp exige a janela de 24h aberta. `media_url` vai junto de `body` (legenda). `scheduled_at` vale só para template e precisa ter fuso.

## Webhooks

```python
from arara_api_sdk import verify_webhook_signature

ok = verify_webhook_signature(
    payload=request_body_bytes,  # corpo cru, antes de interpretar o JSON
    signature=headers["X-Arara-Signature"],
    timestamp=headers["X-Arara-Timestamp"],
    secret=os.environ["ARARA_WEBHOOK_SECRET"],  # whsec_..., do painel
)
```

Por padrão, entregas com mais de 5 minutos de diferença são recusadas (`tolerance_seconds`). A entrega é repetida em caso de falha: deduplique por `X-Arara-Delivery-Id`.

## Idempotência e retries

`messages.send`, `messages.send_batch` e `campaigns.create` sempre mandam `Idempotency-Key`. Se você não passar `idempotency_key`, o SDK gera um UUID v4 por chamada e usa a mesma chave em todas as tentativas daquela chamada: um timeout depois de a API aceitar não vira envio duplicado.

Timeout, erro de conexão, 5xx e 429 são repetidos até `max_retries` (backoff exponencial, ou o `Retry-After` do 429 e do 503). `Retry-After` acima de 60s e `MARKETING_FREQUENCY_EXCEEDED` não são repetidos. GET, PUT e DELETE repetem livremente; POST e PATCH só repetem quando levam `Idempotency-Key` não vazia (chave só com espaços conta como ausente; nos métodos do SDK ela é trocada por um UUID gerado).

## Recursos

```python
client.auth.me()                                   # GET /auth/me (ADMIN)

client.messages.send(request, idempotency_key=None)
client.messages.send_batch(batch_request)          # até 1000 destinatários, um sender por lote
client.messages.get(message_id)
client.messages.list_by_batch(batch_id)

page = client.templates.list(name=None, status=None, page=0, size=50, number_id=None)
page.data, page.pagination.total_pages
client.templates.create(CreateTemplateRequest(name=..., category="UTILITY", body="Olá {{1}}", samples={"1": "Ana"}))
client.templates.get(template_id)                  # sempre pelo id (UUID)
client.templates.get_status(template_id)
client.templates.analytics(template_id, period="30d")
client.templates.delete(template_id)

client.campaigns.create(campaign_request, idempotency_key=None)
client.campaigns.list(page=0, size=20, status=None, number_id=None)   # content, total_pages, total_elements
client.campaigns.get(campaign_id)
client.campaigns.cancel(campaign_id)

client.opt_outs.list()
client.opt_outs.create("+5511987654321", reason="pediu para sair")
client.opt_outs.get("+5511987654321")
client.opt_outs.delete("+5511987654321")

client.smart_links.list(page=0, size=50)           # Page com data e pagination
client.wallet.transactions(date_from="2026-12-01", date_to="2026-12-31")
client.contacts, client.conversations, client.numbers
```

Para achar um template pelo nome, use `client.templates.list(name="...")` e pegue o `id` do resultado.

Todo método tem a versão `_async` (`send_async`, `list_async`, ...).

## Erros

Todo erro herda de `AraraError` e traz `status_code`, `code`, `message`, `details` e `retry_after`, lidos do envelope `{"error": {"code", "message", "details"}}` (ou de `{"error": "..."}`, em algumas rotas). Contato inexistente responde 422, não 404.

| Situação | Exceção |
|---|---|
| 401 | `AraraAuthError` |
| 403 sem envelope (`{timestamp, status, error, path}` ou vazio): sem permissão (ex.: não ADMIN) ou rota inexistente | `AraraForbiddenError` (mensagem = campo `error` do corpo) |
| 403 `PLAN_FEATURE_LOCKED` | `AraraPlanFeatureLockedError` (`feature`, `current_plan`, `upgrade_to`) |
| 403 com outro código (`PLAN_LIMIT_REACHED`, `ACCOUNT_NOT_ACTIVATED`...) | `AraraApiError` (com `code`) |
| 400 | `AraraValidationError` |
| 404 | `AraraResourceNotFoundError` |
| 422 (`INVALID_RECIPIENT`, `RECIPIENT_OPTED_OUT`, `TEMPLATE_PAUSED`...) | `AraraUnprocessableError` |
| 429 | `AraraRateLimitError` |
| 5xx | `AraraServerError` |
| timeout / conexão | `AraraTimeoutError` / `AraraConnectionError` |

```python
from arara_api_sdk import AraraPlanFeatureLockedError, AraraUnprocessableError

try:
    client.campaigns.create(request)
except AraraPlanFeatureLockedError as e:
    print(f"Disponível a partir do plano {e.upgrade_to}")
except AraraUnprocessableError as e:
    print(e.code, e.details)
```

## Configuração

```python
client = AraraClient(
    api_key="...",
    timeout=30.0,
    max_retries=3,
    base_url="https://api.ararahq.com",
)
```

Também por variáveis de ambiente: `ARARA_API_KEY`, `ARARA_BASE_URL`, `ARARA_TIMEOUT`, `ARARA_MAX_RETRIES`.

## Desenvolvimento

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[test]" ruff build
ruff check arara_api_sdk
python -m pytest
python -m build
```

Publicação: cada push na `main` publica no PyPI (Trusted Publishing) se a versão do `pyproject.toml` ainda não existir lá, e cria a tag e o release no GitHub. Ver `CHANGELOG.md`.

## Licença

MIT. Ver `LICENSE`.
