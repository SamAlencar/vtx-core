# Golden path 3 — Webhook idempotente e job com retry

> VTX-268 · Padrão 3 de 5 · Autocontido: leia só este arquivo para adaptar.

## Entrada

Pedido típico: "receber webhook do provedor e processar em segundo
plano". Pré-condições: o provedor assina o corpo (HMAC) e manda um id
de evento estável; reentrega é normal, não exceção. Saída esperada:
evento repetido não duplica efeito, falha transitória tenta de novo
com espera crescente e falha definitiva para com registro.

## Arquivos

- `app/webhook.py` — verifica assinatura, deduplica, enfileira.
- `app/job.py` — processa com retry limitado e backoff com jitter.
- `tests/test_webhook_job.py` — assinatura, duplicado, retry, teto.

## Código mínimo

Verifique a assinatura sobre os bytes crus antes de interpretar o
JSON, compare com `hmac.compare_digest` e deduplique pela chave de
idempotência (id do evento) numa tabela com unicidade, gravando o
registro e o job na **mesma transação** (outbox): registrar sem
enfileirar perde o evento, enfileirar sem registrar duplica. A
segunda entrega responde sucesso sem reprocessar.

```python
import hashlib
import hmac


def assinatura_valida(corpo_cru, assinatura, segredo):
    if not isinstance(corpo_cru, (bytes, bytearray)) or not segredo:
        return False
    if not isinstance(assinatura, str) or not assinatura:
        return False
    esperado = hmac.new(bytes(segredo), bytes(corpo_cru),
                        hashlib.sha256).hexdigest()
    return hmac.compare_digest(esperado, assinatura)


def receber(corpo_cru, assinatura, segredo, eventos):
    if not assinatura_valida(corpo_cru, assinatura, segredo):
        return 401, {"erro": "assinatura inválida"}
    evento = eventos.interpretar(corpo_cru)
    evento_id = evento.get("id") if isinstance(evento, dict) else None
    if not isinstance(evento_id, str) or not evento_id.strip():
        return 400, {"erro": "evento sem id estável"}
    # registrar_com_outbox grava registro + job numa transação só.
    if not eventos.registrar_com_outbox(evento_id.strip()):
        return 200, {"duplicado": True}
    return 202, {"aceito": True}


def espera_retry(tentativa, aleatorio):
    """Backoff exponencial com jitter e teto: 1s, 2s, 4s... até 60s."""
    tentativa = max(0, tentativa)
    base = min(2 ** tentativa, 60)
    fracao = min(1.0, max(0.0, aleatorio()))
    return base / 2 + fracao * (base / 2)
```

O job é idempotente por construção (efeito chaveado pelo id do
evento), tenta no máximo um número nomeado de vezes (ex.: 5) só em
erro transitório (rede, 429, 5xx), respeita `Retry-After` quando
vier e, ao esgotar, grava o evento como morto com o motivo — nunca
descarta em silêncio nem tenta para sempre.

## Testes

- Assinatura errada ou ausente: `401`, nada enfileirado.
- Mesmo evento duas vezes: um efeito só, segunda resposta `200`.
- Erro transitório duas vezes e sucesso na terceira: efeito único.
- Erro permanente (payload inválido): sem retry, registro de morto.
- Espera cresce, tem jitter e respeita o teto (relógio/aleatório
  injetados, sem dormir no teste).

## Comandos

```bash
python -m pytest tests/test_webhook_job.py -q
```

## Erros comuns

- Verificar assinatura sobre JSON reserializado: os bytes mudam e a
  assinatura nunca bate (ou pior, é desligada "para funcionar").
- Deduplicar só em memória: reinício reprocessa tudo.
- Retry sem teto nem jitter: tempestade sincronizada contra o
  provedor já caído.
- Responder erro para evento duplicado: o provedor reentrega para
  sempre.

## Anti-padrões

- Processar o efeito pesado dentro da requisição do webhook.
- Confiar em campo do payload sem assinatura ("veio do provedor").
- Guardar o segredo no código, no teste ou no log.

## Adaptação

Troque provedor/evento mantendo bytes crus + `compare_digest`,
chave de idempotência persistente e retry com teto/jitter/morto
registrado. Se o provedor não assinar, exija outro canal verificável
antes de aceitar o evento. Referência quando precisar aprofundar:
pagamentos/assinaturas e orquestração na base; este exemplo basta
para começar.
