---
name: fluxos-do-bot
description: Regras de negócio do bot de vendas, validadas com o dono do projeto. Use antes de implementar ou alterar menus, conversa, produtos, categorias, marcas, catálogo, carrinho, pedido, pagamento, Pix, status, endereço, CEP ou atendimento humano, e para tirar dúvidas sobre como o bot deve se comportar.
---

# Fluxos do bot

As regras completas ficam em `doc/bot/`. Leia o arquivo do assunto antes de escrever código:

| Assunto | Arquivo |
|---|---|
| Menu inicial, pedido, carrinho e pagamento | `doc/bot/fluxo-pedido.md` |
| Produtos, categorias, marcas, filtro e exclusão | `doc/bot/catalogo.md` |
| Consulta de status e página do pedido | `doc/bot/fluxo-status.md` |
| Cadastro de endereço por CEP | `doc/bot/fluxo-endereco.md` |
| O que está decidido, em aberto e fora do MVP | `doc/bot/decisoes.md` |

## Como implementar

1. Localize no fluxo o passo que você vai construir. Anote de onde o cliente vem e para onde vai.
2. Se a regra não estiver escrita, ou estiver em "Em aberto", pergunte ao usuário. Não invente.
3. Escreva um teste por regra, com o nome dizendo a regra
   (`test_segunda_resposta_invalida_oferece_atendente`).
4. Se o usuário mudar uma regra, atualize `doc/bot/` no mesmo commit.

## Estado da conversa

- Guarde no banco em que passo cada cliente está. O processo pode reiniciar entre duas mensagens.
- Cada passo recebe o texto do cliente e devolve o próximo passo e as mensagens a enviar. Deixe essa
  decisão em uma função pura, sem rede, para testar cada caminho.
- O número do menu depende do que foi mostrado. "Continuar carrinho" e "Status" somem quando não se
  aplicam, então guarde quais opções o cliente viu.
- Conte as respostas inválidas por passo e zere quando ele acertar.
- Aceite variações simples: espaços, `1.`, `1 -`.

## Armadilhas

- Carrinho vazio não conta como carrinho salvo.
- Cancelar o pedido não apaga o carrinho.
- Existem dois avisos diferentes: pagamento **recusado** e pagamento **pendente**.
- "Estimado" vira "Entregue em", com data e hora reais, quando o pedido é entregue.
- O atendimento humano acontece em outro número. O bot só envia o contato.
