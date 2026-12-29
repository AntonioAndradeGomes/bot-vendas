# Fluxo de novo endereço

[Ver diagrama](../diagramas/fluxo-novo-endereco.png)

O cadastro acontece na conversa.

1. O bot pede o CEP.
2. O cliente digita. Se o CEP não existe, o bot avisa e pede de novo; na segunda vez, oferece o atendente.
3. O bot mostra o que encontrou:
   - **Com rua**: "1 - Está certo" ou "2 - Digitar outra rua".
   - **Sem rua**: mostra bairro e cidade e pede a rua. Pede também o bairro, se faltar.
4. Pede o número. Aceita `S/N`.
5. Pede o complemento. "0 - Não tem".
6. Pede o ponto de referência. "0 - Pular".
7. Mostra o endereço completo: "1 - Salvar" ou "2 - Corrigir".
   - Em "Corrigir", o cliente escolhe o campo, digita o novo valor e vê o resumo de novo.
   - Se corrigir o CEP, o bot busca outra vez e volta ao passo 3.
8. O endereço fica salvo e o bot envia o link do catálogo.

## Campos

| Campo | De onde vem | Obrigatório |
|---|---|---|
| CEP | Cliente | Sim |
| Cidade e UF | CEP | Sim |
| Bairro | CEP ou cliente | Sim |
| Rua | CEP ou cliente | Sim |
| Número | Cliente | Sim, ou `S/N` |
| Complemento | Cliente | Não |
| Ponto de referência | Cliente | Não |

## Regras

- O destinatário é o nome e o número do WhatsApp do cliente.
- CEP de outra cidade é aceito. Quando o endereço é salvo, o bot avisa a loja.
- Se a consulta de CEP estiver fora do ar, o cliente digita também a cidade e o bairro (provisório).
- Editar ou excluir um endereço salvo fica para depois do MVP.

Candidata para a consulta: [ViaCEP](https://viacep.com.br/). O uso em grande volume pode ser bloqueado.
