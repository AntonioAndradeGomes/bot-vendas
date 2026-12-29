# Fluxo de status do pedido

[Ver diagrama](../diagramas/fluxo-status-pedido.png)

**1.** A opção "Status do pedido" só aparece para quem já fez algum pedido.

**2.** Quem tem um só pedido vai direto para os detalhes (passo 4).

**3.** Quem tem mais de um escolhe:
- **Último pedido**: vai para os detalhes.
- **Outro pedido**: o bot lista os 5 últimos. "0 - Ver mais" lista mais 10 por vez, enquanto houver.

```
1 - 1663389951124-01
    21/09 | R$ 29,99 | Entregue
2 - 1663389951123-01
    14/09 | R$ 52,40 | Entregue

0 - Ver mais
```

**4.** O bot envia os detalhes do pedido.

**5.** Depois, pergunta se o cliente quer mais detalhes:
- **Ver detalhes**: envia o link `url/pedido/<número>`.
- **Ver outro**, se houver: volta para a lista.

**6.** No site, o cliente digita um código de uso único enviado pelo bot e vê a página do pedido.

## Mensagem de detalhes

Dados fictícios:

```
📋 DETALHES DO PEDIDO #1663389951124-01
Status: Finalizado
Status de pagamento: Pago
Status de entrega: ✅ Entregue com sucesso!
Criado em: 21 de setembro
Valor total: R$ 29,99

📍 INFORMAÇÕES DE RECEBIMENTO
Tipo: Econômica
Endereço: Rua Exemplo, 100, Bloco 1, apto 101 - Centro, Maceió - AL, 57000-000 - Em frente à padaria
Entregue em: 22 de setembro às 22:46

📞 CONTATO
Destinatário: Cliente Exemplo
Telefone: ●●●●●●

ITENS DO PEDIDO
- Sabão Líquido 5 L (Qtd: 1 | R$ 29,99)

🚛 Pedido entregue, você pode ver mais detalhes em: url/pedido/1663389951124-01
```

O que muda conforme a situação:

- **Antes da entrega**, "Entregue em" vira "Estimado". Depois, mostra a data e a hora reais.
- **Aguardando pagamento**, a última linha vira
  `💳 Aguardando pagamento, pague em: url/pagar/<número>`.
- O frete não aparece no MVP.

O destinatário é o nome e o número do WhatsApp do cliente.
