# Fluxo de pedido

[Ver diagrama](../diagramas/fluxo-inicial-pedidos.png)

## Na conversa

**1. O cliente manda uma mensagem.** O bot mostra o menu, só com as opções que se aplicam:

| Opção | Quando aparece | O que faz |
|---|---|---|
| Fazer pedido | Sempre | Segue para o endereço |
| Continuar carrinho | Se há carrinho salvo com produtos | Envia o link do carrinho |
| Status do pedido | Se o cliente já fez algum pedido | Abre o [fluxo de status](fluxo-status.md) |
| Falar com atendente | Sempre | Envia o contato de alguém da loja |

**2. O cliente escolhe "Fazer pedido".**

**3. O bot pergunta o endereço de entrega.**
- Com endereços salvos: lista numerada e a opção "Novo endereço".
- Sem nenhum: só "Novo endereço", que abre o [cadastro](fluxo-endereco.md).

**4. O cliente escolhe um endereço salvo**, ou termina de cadastrar um novo.

**5. O bot envia o link do catálogo.**

## No site

**6. O cliente escolhe os produtos, abre o carrinho e toca em "Confirmar pedido".**
- O catálogo mostra só produtos ativos, com filtro por várias categorias e marcas. Veja
  [Catálogo](catalogo.md).
- O pedido é criado como `aguardando_pagamento`.
- Se ele tinha outro pedido com pagamento pendente, o antigo é cancelado.

Depois, ele faz o pagamento.

**7. Sem pagamento, o carrinho continua salvo** para a próxima conversa.

## Pagamento e avisos

| Acontecimento | Pedido | Carrinho | O bot avisa |
|---|---|---|---|
| Aprovado | Segue para a preparação | | Sim |
| Recusado | Continua aguardando | Mantido | Sim |
| Pendente | Continua aguardando | Mantido | Sim |
| 30 minutos sem pagar | Cancelado | Mantido | Sim |
| Saiu para entrega | `saiu_para_entrega` | | Sim |
| Entregue | `entregue` | | Sim |
| Cancelado | `cancelado` | | Sim |

A entrada em preparação não tem aviso próprio.

## Status do pedido

```
aguardando_pagamento ──> em_preparacao ──> saiu_para_entrega ──> entregue
         │
         └──> cancelado
```

Os nomes dos status vêm do diagrama. Se a loja pode cancelar um pedido já pago, e o que acontece com o
dinheiro, ainda não foi definido. Veja [Decisões](decisoes.md).
