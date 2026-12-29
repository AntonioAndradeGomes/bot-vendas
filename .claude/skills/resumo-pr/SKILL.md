---
name: resumo-pr
description: Escreve o título e a descrição de um pull request a partir das mudanças da branch atual. Use ao abrir um PR, resumir o que mudou na branch ou preparar o texto para revisão.
---

# Resumo do pull request

1. Veja os commits e as mudanças:

```bash
git log main..HEAD --oneline
git diff main...HEAD --stat
git diff main...HEAD
```

2. Escreva o título no formato dos commits: `feat(pedidos): cancela pedido com Pix vencido`.
3. Escreva o corpo:

```markdown
## Resumo
O que muda para quem usa e por quê, em até 3 itens.

## Mudanças
- Decisões e pontos que merecem atenção na revisão

## Como testar
- [ ] Passo a passo que mostra a mudança funcionando
- [ ] `uv run pytest`

## Atenção
Migrações, variáveis novas no `.env`, dependências. Apague esta parte se não houver nada.
```

Descreva o resultado, não cada arquivo: a lista já aparece no GitHub. Não marque como feito um teste que
não foi rodado. Se existir `.github/pull_request_template.md`, siga o modelo de lá.

Entregue o texto ao usuário. Só abra o PR se foi isso que ele pediu.
