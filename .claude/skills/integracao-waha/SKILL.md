---
name: integracao-waha
description: Como enviar e receber mensagens do WhatsApp pelo WAHA neste projeto. Use ao criar ou alterar o webhook, o envio de mensagens, a sessão, o QR code, a configuração do WAHA no Docker ou o tratamento de chatId, LID e telefone.
---

# Integração com o WAHA

O WAHA não é oficial e o número pode ser bloqueado. Por isso: só responda a quem escreveu, avise
apenas sobre pedidos existentes e nunca envie em massa.

A API muda com frequência. Confira a [documentação](https://waha.devlike.pro/docs/) da versão em uso
antes de escrever código que dependa de um campo.

## Camada de envio

As regras do bot conhecem só uma interface pequena, para trocar o WAHA pela API oficial depois:

```python
from typing import Protocol


class CanalDeMensagens(Protocol):
    def enviar_texto(self, chat_id: str, texto: str) -> None: ...
```

A implementação do WAHA fica em um único módulo. Os testes usam uma versão falsa, que guarda as
mensagens em uma lista.

## Enviar

`POST /api/sendText`, com o cabeçalho `X-Api-Key`:

```json
{"session": "default", "chatId": "111111111111111@lid", "text": "Olá!"}
```

- Use o mesmo `chatId` que chegou na mensagem. Não monte a partir do telefone.
- Defina um tempo limite na requisição e trate a falha: registre no log e tente de novo mais tarde.
- Use menus numerados em texto. Botões e listas dependem do motor do WAHA.
- Envie depois que o banco confirmar, com `transaction.on_commit()`.

## Receber

O WAHA chama o nosso webhook com um JSON assim (só os campos que interessam):

```json
{
  "id": "evt_01...",
  "event": "message",
  "session": "default",
  "payload": {"id": "...", "from": "111111111111111@lid", "fromMe": false, "body": "1"}
}
```

Na ordem:

1. Aceite só POST e confira a assinatura sobre o corpo cru: cabeçalho `X-Webhook-Hmac`, algoritmo
   `sha512`. Compare com `hmac.compare_digest`. Se não bater, responda 401.
2. Ignore o que não for `event: "message"`, o que tiver `fromMe: true` e o que vier de grupo (`@g.us`),
   canal (`@newsletter`) ou status (`status@broadcast`).
3. Descarte repetições: grave o `id` da mensagem com restrição de unicidade. O WAHA reenvia quando não
   recebe resposta.
4. Responda 200 rápido. Um erro nosso ao tratar a mensagem vai para o log e não se perde em silêncio.

```python
def assinatura_valida(corpo: bytes, assinatura: str, chave: str) -> bool:
    esperada = hmac.new(chave.encode(), corpo, hashlib.sha512).hexdigest()
    return hmac.compare_digest(esperada, assinatura)
```

## Quem é o cliente

- `@lid` é um identificador interno, hoje o mais comum em conversas diretas. `@c.us` traz o telefone.
- Para obter o telefone de um LID: `GET /api/{session}/lids/{lid}`, com o `@` escrito como `%40`. O
  campo `pn` pode vir nulo, então o cadastro não pode depender dele.
- Identifique o cliente pelo `chatId`. Guarde o telefone em outro campo, opcional.

## Configuração

Variáveis do contêiner: `WHATSAPP_HOOK_URL`, `WHATSAPP_HOOK_EVENTS=message,session.status` e
`WHATSAPP_HOOK_HMAC_KEY`. A chave da API e a do HMAC ficam no `.env`.

O evento `session.status` avisa quando a sessão cai. `SCAN_QR_CODE` pede uma nova leitura do QR code e
`FAILED` indica erro: nos dois casos, avise a loja, porque o bot parou de vender.

## Testes

- Nunca chame o WAHA de verdade.
- Cubra: assinatura errada, mensagem repetida, mensagem própria, grupo, corpo vazio e falha no envio.
