# Changelog

## 2.1.0 - 2026-12-31

### Permissões
- Só uma pessoa logada altera a recarga automática: a API recusa essa escrita a chaves de API (`403 DASHBOARD_ONLY`). Altere pelo painel. O método continua no SDK e a consulta não mudou.

Alinha o SDK à API atual.

### Novo
- `SendMessageRequest` envia `channel` (`sms`, `email`), `subject`, `html`, `reply_to_email`, `interactive`, `location`, `reaction`, `charge` e `type`.
- `MessageResponse` traz `channel`, `provider_error_code` e `times`.
- `verify_webhook_signature`.
- `BatchMessageRequest.sender`; itens do lote aceitam `smart_link_param`, `smart_link_url` e `media_url`.
- Resposta de conversa aceita `media_url`.
- Filtro `number_id` em templates e campanhas, período em `wallet.transactions`, `number_id` na criação de template e campos novos em números, carteira, templates, campanhas e contatos.

### Correções
- `conversations.reply` e `wallet.update_auto_recharge` quebravam ao montar o JSON.
- `code` é lido do corpo `{"error": "...", "message": "..."}`.
- `Retry-After` é respeitado também no 503; `MARKETING_FREQUENCY_EXCEEDED` não é repetido.
- `MessageResponse.id` pode ser nulo.

### Atenção
- `BatchMessageItem.sender` está obsoleto. Quando todos os itens têm o mesmo valor, ele passa para o lote; valores diferentes agora levantam erro (antes eram ignorados).
- `scheduled_at` sem fuso agora levanta erro antes da chamada.
- `CampaignRequest.ab_test` está obsoleto: a API recusa.

## 2.0.1 - 2026-11-15

Descrição do pacote e README alinhados à descrição atual da AraraHQ. Sem mudança de código.

## 2.0.0 - 2026-09-24

Alinha o SDK ao contrato real da API por chave. Versão major porque remove recursos e muda retornos.

### Quebras
- Removidos `payments`, `brain`, `organizations`, `users` e `api_keys`: nenhum deles é alcançável por API key (403 ou rota inexistente).
- `templates.list()` e `smart_links.list()` devolvem `Page` (`data` + `pagination`) em vez de lista; aceitam `page`/`size` (e `name`/`status` em templates).
- `CreateTemplateRequest` manda `body` (obrigatório), `header`, `headerType`, `footer`, `buttons`, `samples`, `variableExamples` e `carouselCards`. `structure_json` saiu (a API ignorava e respondia 400).
- 401 levanta `AraraAuthError`; 403 sem envelope (chave sem permissão, rota fora da allowlist) levanta `AraraForbiddenError`; 403 com código levanta `AraraApiError` (ou `AraraPlanFeatureLockedError` para `PLAN_FEATURE_LOCKED`, com `feature`, `current_plan`, `upgrade_to`); 422 levanta `AraraUnprocessableError`.
- POST/PATCH sem `Idempotency-Key` não são mais repetidos em timeout, erro de conexão, 5xx ou 429.

### Novo
- `auth.me()` (`GET /auth/me`, exige chave ADMIN): `name`, `email`, `role`, `email_pending`.
- `messages.send` e `campaigns.create` sempre enviam `Idempotency-Key`: a do caller (`idempotency_key=`) ou um UUID v4 gerado por chamada e reaproveitado em todos os retries.
- `messages.send_batch` (até 1000 destinatários, resultado por item em `BatchMessageItemResponse`) e `messages.list_by_batch`.
- `campaigns.list`, `campaigns.get`, `campaigns.cancel`; `CampaignRequest` aceita `scheduled_at` e `ab_test`.
- `templates.analytics(id, period)`.
- `opt_outs` (`list`, `create`, `get`, `delete`).
- Todo erro expõe `status_code`, `code`, `message`, `details` e `retry_after`.

### Correções
- `MessageResponse.cost` é opcional (nulo em TEST, agendada ou sem pré-cálculo) e ganhou `reason`. Antes o SDK lançava depois de a API já ter aceitado o envio.
- Resposta 200 sem corpo (ex.: cancelar campanha) devolve `None` em vez de quebrar no parse.
- Configuração e modelos sem APIs obsoletas do pydantic (`class Config`, `Field(env=...)`).

### Publicação
- Publica no PyPI a cada push na `main` via Trusted Publishing quando a versão do `pyproject.toml` ainda não existe, e cria a tag `vX.Y.Z` com release no GitHub.
