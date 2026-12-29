---
name: qualidade-codigo
description: Roda Ruff, Pyright e testes em uma pasta e relata os problemas por gravidade. Use para conferir a qualidade do código, procurar erros de lint ou de tipos, ou fazer uma verificação completa antes de entregar.
argument-hint: "[pasta]"
---

# Qualidade do código

Alvo: $ARGUMENTS (se estiver vazio, o projeto todo)

1. Rode as verificações:

```bash
uv run ruff check <alvo>
uv run ruff format --check <alvo>
uv run pyright <alvo>
uv run pytest
uv run manage.py makemigrations --check --dry-run
```

2. Leia o código do alvo, sem migrações, e procure o que as ferramentas não veem:
   - [ ] Erro escondido em `except`
   - [ ] Consulta dentro de laço (N+1)
   - [ ] Regra de negócio na view ou no template
   - [ ] View sem restrição de método ou sem conferir o dono do dado
   - [ ] Webhook ou tarefa que não pode rodar duas vezes
   - [ ] Comportamento sem teste
   - [ ] Regra diferente de `doc/bot/`

3. Relate por gravidade (crítico, atenção, sugestão), com `arquivo:linha` e a correção sugerida. Diga
   quais comandos passaram e quais falharam.

Esta skill só relata. Para corrigir lint, formato e tipos, use `/corrigir`.
