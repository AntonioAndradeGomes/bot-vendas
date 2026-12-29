---
name: preparar-tarefa
description: Prepara o contexto antes de começar uma tarefa, explorando o código, as regras do bot e as dúvidas em aberto. Use no início de uma funcionalidade ou correção maior, ou quando pedirem para entender o projeto antes de mexer.
argument-hint: "[descrição da tarefa]"
---

# Preparar uma tarefa

Tarefa: $ARGUMENTS

Entenda o suficiente para começar com segurança. Não escreva código do projeto nesta etapa.

1. Leia `CLAUDE.md` e, se a tarefa envolve o bot, o fluxo em `doc/bot/`.
2. Encontre o código relacionado: models, views, templates, testes e quem usa cada um.
3. Veja o histórico recente dessa parte com `git log --oneline -- <caminho>`.
4. Liste as dúvidas que mudam o resultado e pergunte ao usuário, todas de uma vez. O que der para
   descobrir no código, descubra.
5. Grave o resultado em `.claude/tarefas/<nome-curto>/contexto.md`:

```markdown
# <Tarefa>

## Objetivo
## Regras que se aplicam (com o arquivo de origem)
## Arquivos envolvidos
## Plano, em passos pequenos
## Decisões e dúvidas
```

Escreva para alguém que vai continuar em outra conversa, sem nada do que você viu nesta. A pasta
`.claude/tarefas/` fica fora do Git.

Termine com um resumo curto do plano e das dúvidas.
