# Primeiros passos

Os comandos são para o PowerShell. O código está em
[github.com/AntonioAndradeGomes/bot-vendas](https://github.com/AntonioAndradeGomes/bot-vendas).

## 1. Preparar a máquina

Instale o [uv](https://docs.astral.sh/uv/) e o Git. O Docker só será necessário quando o WAHA for
configurado. Depois, baixe o projeto e instale as dependências:

```powershell
git clone https://github.com/AntonioAndradeGomes/bot-vendas.git
cd bot-vendas
uv sync
```

O clone já abre na `develop`, a branch de desenvolvimento. A `main` guarda só as versões lançadas.

O `uv sync` instala o Python da versão certa e todos os pacotes, inclusive os de desenvolvimento:

| Pacote | Para que serve |
|---|---|
| `django` | O framework do site e do painel |
| `django-jazzmin` | O visual do painel. As cores e os ícones ficam no fim do `config/settings.py` |
| `python-dotenv` | Lê os segredos do `.env` |
| `pytest`, `pytest-django` | Rodam os testes |
| `factory-boy` | Cria dados de teste |
| `pytest-mock` | Simula WAHA, pagamento e CEP |
| `django-extensions` | Lista rotas e models. Só é carregado com `DEBUG` ligado |
| `django-stubs` | Faz o Pyright entender os models do Django |
| `ruff`, `pyright` | Lint, formato e tipos |

## 2. Criar o `.env`

A `SECRET_KEY` fica no `.env`, que não vai para o Git. Sem ela, o Django não inicia. Copie o modelo e
gere uma chave:

```powershell
Copy-Item .env.example .env
uv run python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Abra o `.env` e cole a chave depois de `SECRET_KEY=`. Use uma chave diferente em cada máquina e outra
em produção. Depois, confira se está tudo certo e crie o banco local:

```powershell
uv run manage.py check
uv run manage.py migrate
uv run manage.py createsuperuser
```

O último comando cria o seu acesso ao painel. Com o servidor ligado (`uv run manage.py runserver`), o
painel fica em http://127.0.0.1:8000/admin/, em português. Lá a loja cadastra as categorias e os
produtos.

## 3. Abrir o Claude Code

```powershell
claude
```

Na primeira vez, confirme que confia na pasta. Os hooks e as permissões do projeto dependem disso. Para
conferir se tudo carregou:

| Digite | O que deve aparecer |
|---|---|
| `/hooks` | Três hooks: `UserPromptSubmit`, `PreToolUse` e `PostToolUse` |
| `/skills` | As 18 skills do projeto |
| `/agents` | `revisor-de-codigo` e `fluxo-git` |
| `/status` | As configurações do projeto em uso |

## 4. Rotina de trabalho

O projeto segue o [Git Flow](git-flow.md). A `main` e a `develop` só recebem código por pull request, e
um hook bloqueia edições direto nelas.

1. **Atualize e crie a branch**: `git switch develop`, `git pull` e
   `git switch -c feature/cadastro-de-produtos`. Para corrigir um erro ainda não lançado, use `bugfix/`.
   Se esquecer, o hook bloqueia a edição e o Claude cria uma.
2. **Prepare**, se a tarefa for grande: `/preparar-tarefa cadastro de produtos no painel`.
3. **Implemente**: descreva o que quer. As skills entram conforme o assunto.
4. **Revise**: "use o revisor-de-codigo nas mudanças".
5. **Entregue**: peça o commit e o pull request para a `develop`. O `/resumo-pr` escreve a descrição.
6. **Junte**: espere o CI passar, faça o merge no GitHub e volte ao passo 1.

Para lançar uma versão na `main` ou corrigir algo urgente em produção, siga as seções de release e
hotfix do [Git Flow](git-flow.md).

As automações do GitHub Actions vêm desligadas. Para ligar, veja [github-actions.md](github-actions.md).

## Quando algo não funciona

| Problema | O que fazer |
|---|---|
| `uv` não é reconhecido | Feche e abra o terminal depois de instalar o uv |
| `KeyError: 'SECRET_KEY'` | Falta o `.env` ou a chave nele. Refaça o passo 2 |
| O hook não roda | Confirme que confiou na pasta e veja `/hooks` |
| Erros de tipo estranhos nos models | Rode `uv sync` para instalar o `django-stubs` |
| `TemplateDoesNotExist` | Adicione `BASE_DIR / "templates"` em `TEMPLATES[0]["DIRS"]`, no `settings.py` |
| `Edição bloqueada: a main e a develop só recebem código por pull request` | Crie uma branch `feature/` a partir da `develop` |
