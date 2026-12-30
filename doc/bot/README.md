# O bot

O bot vende produtos de limpeza de uma loja pelo WhatsApp. A conversa cuida do endereço, dos avisos e do
status. A escolha dos produtos e o pagamento acontecem no site, aberto por um link.

| Fluxo | Documento | Diagrama |
|---|---|---|
| Pedido, carrinho e pagamento | [fluxo-pedido.md](fluxo-pedido.md) | [imagem](../diagramas/fluxo-inicial-pedidos.png) |
| Produtos, categorias, marcas e filtro | [catalogo.md](catalogo.md) | [banco](../diagramas/banco-de-dados.excalidraw) |
| Status do pedido | [fluxo-status.md](fluxo-status.md) | [imagem](../diagramas/fluxo-status-pedido.png) |
| Novo endereço | [fluxo-endereco.md](fluxo-endereco.md) | [imagem](../diagramas/fluxo-novo-endereco.png) |
| Recuperação de carrinho (depois do MVP) | [decisoes.md](decisoes.md) | [imagem](../diagramas/fluxo-recuperacao-carrinho.png) |

Os arquivos `.excalidraw`, na mesma pasta das imagens, abrem para edição em
[excalidraw.com](https://excalidraw.com).

## Regras que valem em todos os fluxos

1. **Menus numerados.** O cliente responde com o número da opção.
2. **Resposta fora do menu.** O bot repete as opções. Na segunda vez, oferece o atendente.
3. **Atendimento humano.** O bot envia o contato de uma pessoa da loja, em outro número de WhatsApp. A
   conversa continua por lá.
4. **O bot não inicia conversa**, a não ser para avisar sobre um pedido do cliente. O WAHA não é oficial,
   e mensagens não solicitadas aumentam o risco de bloqueio do número.

## Vocabulário

| Termo | Significado |
|---|---|
| Carrinho | Produtos escolhidos e ainda não confirmados. Vazio não conta como salvo |
| Pedido | Nasce quando o cliente toca em "Confirmar pedido" |
| Pendente | Pedido em `aguardando_pagamento` |
| Loja | Quem cadastra produtos e muda o status dos pedidos no painel |
| Catálogo | Produtos ativos que o cliente vê no site |
| Categoria | Grupo de produtos, como Cozinha. O produto pode estar em várias ou em nenhuma |
| Marca | Fabricante do produto. No máximo uma por produto, e opcional |
| Atendente | Pessoa da loja que recebe o cliente em outro número |
