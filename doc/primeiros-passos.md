# Primeiros passos

Os comandos são para o PowerShell, na pasta do projeto.

## 1. Instalar o que falta

```powershell
uv sync
```

As skills de testes e de exploração usam pacotes que ainda não estão no projeto. Instale quando for
escrever os primeiros models:

```powershell
uv add --dev factory-boy pytest-mock django-extensions django-stubs
```

| Pacote | Para que serve |
|---|---|
| `factory-boy` | Criar dados de teste |
| `pytest-mock` | Simular WAHA, pagamento e CEP |
| `django-extensions` | Listar rotas e models. Exige um ajuste no `settings.py`, descrito na skill |
| `django-stubs` | Faz o Pyright entender os models do Django |

## 2. Fazer o primeiro commit

O hook que protege a `main` só começa a valer depois do primeiro commit.

```powershell
# Troca o nome da branch de master para main
git branch -m main

# Mostra o que vai entrar. Não pode aparecer .env, .venv nem db.sqlite3
git add .
git status

git commit -m "chore: cria o projeto Django e a configuração do Claude"
```

**Segredos:** a `SECRET_KEY` fica no `.env`, lido pelo `python-dotenv`. Em uma cópia nova do projeto,
copie o `.env.example` para `.env` e gere uma chave com o comando escrito nele. Sem a chave, o Django
não inicia.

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

1. **Crie a branch**: `git switch -c feat/cadastro-de-produtos`. Se esquecer, o hook bloqueia a edição e
   o Claude cria uma.
2. **Prepare**, se a tarefa for grande: `/preparar-tarefa cadastro de produtos no painel`.
3. **Implemente**: descreva o que quer. As skills entram conforme o assunto.
4. **Revise**: "use o revisor-de-codigo nas mudanças".
5. **Entregue**: peça o commit. Com o GitHub configurado, `/resumo-pr` escreve a descrição do PR.

## Quando algo não funciona

| Problema | O que fazer |
|---|---|
| `uv` não é reconhecido | Feche e abra o terminal depois de instalar o uv |
| O hook não roda | Confirme que confiou na pasta e veja `/hooks` |
| Erros de tipo estranhos nos models | Instale o `django-stubs` |
| `TemplateDoesNotExist` | Adicione `BASE_DIR / "templates"` em `TEMPLATES[0]["DIRS"]`, no `settings.py` |
| `Edição bloqueada: esta é a branch principal` | Crie uma branch |
