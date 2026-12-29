---
name: sincronizar-docs
description: Compara a documentação com o código e aponta o que ficou errado. Use para verificar se README, CLAUDE.md e a pasta doc estão em dia, ou depois de uma mudança grande.
---

# Sincronizar a documentação

1. Veja o que mudou no código:

```bash
git log --since="30 days ago" --name-only --pretty=format: -- "*.py" "*.html" "pyproject.toml" ".claude"
```

2. Ache os documentos que citam esses arquivos, comandos ou regras: `README.md`, `CLAUDE.md` e `doc/`.
3. Confira contra o código:
   - Os comandos rodam e os caminhos existem?
   - As regras em `doc/bot/` são as que o código segue?
   - A coluna "Situação" do `README.md` ainda está certa?
   - As listas em `doc/skills.md`, `doc/hooks.md` e `doc/agents-e-commands.md` batem com `.claude/`?
4. Aponte só o que está **errado**. Falta de documentação só importa se alguém ficaria sem saber usar.

Quando a regra do código e a do documento divergem, não escolha uma: pergunte ao usuário qual vale. O
erro pode estar no código.

Termine com uma lista do que corrigir, com arquivo e trecho. Corrija se o usuário pediu.
