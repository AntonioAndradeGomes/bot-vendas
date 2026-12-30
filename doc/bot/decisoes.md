# Decisões

Quando uma decisão mudar, atualize esta página e o fluxo correspondente no mesmo commit do código.

## Decidido

| Assunto | Decisão |
|---|---|
| Loja | Uma só, de produtos de limpeza. O nome e o logo do painel são neutros, porque o sistema pode vir a atender várias lojas e outros tipos de produto, até digitais |
| WhatsApp | WAHA no MVP, com menus numerados. O risco de bloqueio do número foi aceito |
| Sistema | Django, pelo painel administrativo onde a loja cadastra os produtos, com o tema Jazzmin |
| Categorias do produto | Um produto pode ter nenhuma, uma ou várias |
| Apagar uma categoria | A pessoa marca quais produtos dela quer apagar junto: nenhum, alguns ou todos. Começam desmarcados. O marcado é apagado mesmo que esteja em outra categoria; os demais só saem da categoria |
| Marca do produto | Uma marca tem vários produtos; cada produto tem no máximo uma marca. É opcional |
| Apagar uma marca | A pessoa escolhe entre deixar todos os produtos dela sem marca (o padrão) ou apagar todos |
| Filtro de produtos | Aceita várias categorias e várias marcas ao mesmo tempo. Dentro de cada filtro vale "ou"; entre categoria e marca vale "e". Vale para o painel e para o catálogo |
| Registro de quem criou | O histórico do painel guarda o usuário que criou cada produto, categoria e marca. A página de cada item mostra "Criado por" |
| Histórico | Uma página do painel mostra tudo que foi criado, alterado e apagado, com usuário, data, hora e informações. Só para consulta: ninguém edita nem apaga um registro, e usuário com histórico não pode ser apagado |
| Tirar um produto do catálogo | Desmarcar "ativo", sem apagar |
| Criação do pedido | Em "Confirmar pedido", antes do pagamento |
| Pedido novo com outro pendente | O antigo é cancelado |
| Pix não pago | Cancela em 30 minutos e mantém o carrinho |
| Avisos de status | Pagamento aprovado, saiu para entrega, entregue e cancelado |
| Avisos de pagamento | Pendente e recusado |
| Atendimento humano | O bot envia o contato de uma pessoa da loja |
| Página do pedido | Protegida por um código enviado pelo bot |

As regras de produtos, categorias e marcas estão detalhadas em [Catálogo](catalogo.md).

## Em aberto

| Assunto | O que falta |
|---|---|
| Pagamento | Mercado Pago ou Asaas |
| Tarefas em segundo plano | Confirmar a proposta de usar o banco e um comando do Django, sem Celery nem Redis |
| Atendente | Número e horário. Sugestão: fora do horário, enviar o contato e dizer quando a loja responde |
| Cidade da loja | Necessária para saber quando um CEP é de outra cidade |
| Avisos para a loja | Para qual número o bot avisa sobre CEP de outra cidade |
| Cancelamento de pedido pago | Se a loja pode cancelar e como fica o reembolso |
| Produto sem categoria | Como ele aparece no catálogo, por exemplo em um grupo "Outros" |
| Apagar produto que já foi vendido | O que acontece com ele quando os pedidos existirem. Hoje a exclusão é permitida |
| Estoque | Se o sistema controla a quantidade e em que momento desconta |
| Número do pedido | Como gerar. O exemplo dos fluxos é `1663389951124-01` |
| Prazo de entrega | Como calcular o "Estimado" e quais são os tipos de entrega |

## Fora do MVP

- Frete e área de entrega.
- Editar ou excluir um endereço salvo.
- Recuperação de carrinho: uma IA observa carrinhos com produtos, não comprados nem encerrados, e manda
  uma mensagem com a opção de comprar ou encerrar. Ficou para depois pelo risco de bloqueio do número.
  Falta definir prazo, quantidade de avisos e como pedir a autorização do cliente.
  [Ver diagrama](../diagramas/fluxo-recuperacao-carrinho.png)
- API oficial do WhatsApp, no lugar do WAHA.
- Várias lojas no mesmo sistema.
