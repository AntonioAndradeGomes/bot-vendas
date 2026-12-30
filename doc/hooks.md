# Hooks

Hooks são scripts que o Claude Code roda sozinho em certos momentos. Eles estão ligados no
`.claude/settings.json` e ficam em `.claude/hooks/`. Só valem para o Claude: não afetam quando **você**
edita um arquivo.

| Momento | Script | O que faz |
|---|---|---|
| Você envia um pedido | `sugerir_skills.py` | Sugere as skills que combinam |
| Antes de editar | `proteger_main.py` | Bloqueia edição na `main`, `master` ou `develop` |
| Depois de editar | `conferir_edicao.py` | Formata, confere e testa o arquivo |

## Proteção da main e da develop

No [Git Flow](git-flow.md), a `main` e a `develop` só recebem código por pull request. O Claude
recebe o aviso e cria uma branch `feature/`, `bugfix/` ou `hotfix/`. A edição continua liberada quando:

- o repositório ainda não tem nenhum commit;
- o arquivo é ignorado pelo Git, como as anotações em `.claude/tarefas/`;
- o arquivo está fora do projeto.

O hook cobre as ferramentas de edição. Ele não impede um comando no terminal de alterar arquivos. Para
uma proteção completa, ative também a proteção de branch no GitHub.

## Conferência depois de editar

| Arquivo | O que roda |
|---|---|
| `*.py` | `ruff format`, `ruff check` e `pyright` |
| `test_*.py` | O mesmo e o `pytest` daquele arquivo |
| `models.py` | O mesmo e `gerar_diagramas`, que atualiza o [diagrama do banco](diagramas/banco-de-dados.excalidraw) |
| `pyproject.toml` | `uv sync` |

Migrações ficam de fora. Se algo falhar, o Claude recebe as últimas 30 linhas e corrige. Se der certo,
nada aparece. A edição nunca é desfeita.

O primeiro uso do Pyright demora mais, porque ele baixa alguns arquivos.

## Sugestão de skills

O script compara o seu pedido com as regras em `regras-skills.json` e soma pontos:

| Sinal | Pontos | Exemplo |
|---|---|---|
| `palavras` | 2 cada | "carrinho" |
| `codigo` | 3 | `select_related` colado no pedido |
| `intencoes` | 4 | "crie um teste para..." |
| `caminhos` | 4 | `apps/pedidos/models.py` |
| `pastas` | 4 | algo dentro de `templates/` |

Com 4 pontos ou mais, a skill é sugerida. Aparecem até 5, das mais fortes para as mais fracas.
Maiúsculas e acentos não importam. Nas `palavras`, um asterisco no fim aceita variações: `pedido*` pega
"pedidos".

### Ajustar

- **Uma skill aparece demais**: tire palavras genéricas ou adicione um padrão em `excluir`.
- **Uma skill não aparece**: adicione as palavras que você usa.
- **Escreva as `intencoes` sem acento e em minúsculas**, porque o texto é comparado assim.

### Testar

No PowerShell, sem abrir o Claude:

```powershell
'{"prompt": "crie um teste para o carrinho"}' | uv run python .claude/hooks/sugerir_skills.py
```

## Criar um hook

O script recebe um JSON pela entrada padrão e responde com outro JSON. Use as funções de `comum.py`:

```python
from comum import arquivo_editado, ler_entrada, responder

arquivo = arquivo_editado(ler_entrada())
if arquivo and arquivo.name == "settings.py":
    responder("PostToolUse", additionalContext="Confira se nenhum segredo entrou no settings.py.")
```

Depois, ligue no `settings.json`, copiando a forma dos outros. Os eventos disponíveis estão na
[documentação de hooks](https://code.claude.com/docs/en/hooks).

## Desligar

Remova o bloco do hook no `.claude/settings.json`. Para desligar todos só na sua máquina, crie
`.claude/settings.local.json` com `{"disableAllHooks": true}`.
