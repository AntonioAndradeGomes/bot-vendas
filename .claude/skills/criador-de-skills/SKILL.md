---
name: criador-de-skills
description: Guia para criar ou melhorar skills do projeto. Use quando pedirem uma skill nova, quiserem ajustar uma existente ou notarem que o Claude repete a mesma explicação em várias conversas.
---

# Criar uma skill

Uma skill é um guia que o Claude carrega quando o assunto aparece. Vale criar uma quando o mesmo
conhecimento ou procedimento é explicado mais de uma vez. O que vale para **toda** conversa vai no
`CLAUDE.md`.

## Princípios

- **Escreva só o que o Claude não sabe**: regras deste projeto, decisões, armadilhas. Não ensine Django.
- **Descrição decide tudo**: é a única parte lida antes de carregar. Diga o que a skill faz e quando
  usar, com as palavras que o usuário usaria.
- **Liberdade conforme o risco**: orientação quando há vários caminhos bons; comando exato quando errar
  custa caro.
- **Curta**: até 500 linhas. O detalhe que só serve às vezes vai para `references/`.

## Passo a passo

1. **Entenda o uso.** Peça ou proponha 2 ou 3 frases reais que deveriam ativar a skill.
2. **Procure uma parecida** em `.claude/skills/`. Ampliar costuma ser melhor que duplicar.
3. **Crie a pasta:**

```powershell
uv run python .claude/skills/criador-de-skills/scripts/iniciar_skill.py nome-da-skill
```

4. **Escreva o `SKILL.md`.** Modelos em [references/modelos.md](references/modelos.md).
5. **Valide:**

```powershell
uv run python .claude/skills/criador-de-skills/scripts/validar_skill.py
```

6. **Registre** em `.claude/hooks/regras-skills.json`, para ser sugerida, em `CLAUDE.md` e em
   `doc/skills.md`.
7. **Teste em uma conversa nova** com as frases do passo 1. Veja se ela ativa e se ajuda. Ajuste.

## Estrutura

```
nome-da-skill/
├── SKILL.md       # Obrigatório, com este nome exato
├── references/    # Opcional: textos lidos só quando preciso
├── scripts/       # Opcional: código que seria reescrito toda vez
└── assets/        # Opcional: arquivos usados no resultado
```

Cite no `SKILL.md` cada arquivo extra e quando abri-lo. Rode todo script novo antes de entregar.

## Cabeçalho

| Campo | Uso |
|---|---|
| `name` | Igual ao nome da pasta: minúsculas, números e hífen, sem acento |
| `description` | O que faz e quando usar, até 1024 caracteres, sem `<` nem `>` |
| `argument-hint` | Dica do que digitar depois de `/nome` |
| `disable-model-invocation: true` | Só o usuário pode chamar. Bom para ações com efeito externo |
| `allowed-tools` | Ferramentas liberadas sem perguntar |

`$ARGUMENTS` no texto vira o que o usuário digitou depois do nome.
