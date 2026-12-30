# Catálogo: produtos, categorias e marcas

A loja cadastra tudo pelo [painel](../painel.md). As páginas do catálogo para o cliente ainda não
existem; as regras abaixo já valem para elas.

[Ver diagrama do banco](../diagramas/banco-de-dados.excalidraw) (abra no
[Excalidraw](https://excalidraw.com))

## Como se relacionam

| Relação | Regra |
|---|---|
| Produto e categoria | Um produto pode ter nenhuma, uma ou várias. Uma categoria tem vários produtos |
| Produto e marca | Um produto tem no máximo uma marca, e pode não ter nenhuma. Uma marca tem vários produtos |

## Produto

- **Obrigatórios**: nome, código (SKU) e preço. O SKU não se repete, e o preço é maior que zero.
- **Opcionais**: descrição, unidade (`5 L`, `pacote com 3`), imagem, categorias e marca.
- **Ativo**: só produto ativo aparece no catálogo. Para tirar um produto de venda, desmarque "ativo" em
  vez de apagar.

O nome de uma categoria não se repete, nem o de uma marca. A marca pode ter imagem.

## Filtro

Dá para filtrar por várias categorias e várias marcas ao mesmo tempo:

- Dentro do mesmo filtro vale "ou". Cozinha e Banheiro trazem os produtos que estão em qualquer uma.
- Entre categoria e marca vale "e". Cozinha com a marca Brilha Lar traz só os produtos dessa marca que
  estão em Cozinha.
- Um produto que está em duas categorias marcadas aparece uma vez só.

No painel, "Sem categoria" e "Sem marca" também são opções.

## Ao apagar

| O que se apaga | O que acontece com os produtos |
|---|---|
| Categoria | A pessoa marca quais quer apagar junto: nenhum, alguns ou todos. Os demais só saem da categoria |
| Marca | Uma escolha para todos: ficam sem marca ou são apagados |

- O padrão nunca apaga produto: na categoria, nada começa marcado; na marca, "manter" já vem marcado.
- Um produto marcado é apagado mesmo que também esteja em outra categoria.
- Para apagar os produtos, a pessoa precisa ter essa permissão no painel.

## Quem criou

O sistema guarda o usuário que criou cada produto, categoria e marca, com data e hora. O nome aparece em
"Criado por", na página do item. A página [Histórico](../painel.md#histórico) reúne quem criou, alterou e
apagou.

- Só vale para o que é criado pelo painel. O que entra por outro caminho, como um script, aparece como
  "Não registrado".
- Quando alguém sair da loja, desmarque "ativo" no usuário. O painel não deixa apagar quem tem
  histórico, porque os registros iriam junto.

## Em aberto

- Como um produto sem categoria aparece no catálogo.
- O que acontece ao apagar um produto que já foi vendido, quando os pedidos existirem.
- Se o sistema controla estoque.

Veja [Decisões](decisoes.md).
