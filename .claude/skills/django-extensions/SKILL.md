---
name: django-extensions
description: Comandos do django-extensions para explorar o projeto, como listar rotas, models e configurações, abrir um shell com tudo importado e rodar scripts. Use para entender a estrutura do projeto ou investigar rotas, campos e configurações.
---

# django-extensions

Confira se está instalado: procure `django-extensions` no `pyproject.toml`. Se não estiver, use os
comandos do próprio Django (última seção) ou sugira a instalação:

```powershell
uv add --dev django-extensions
```

Depois, em `config/settings.py`, só para desenvolvimento:

```python
if DEBUG:
    INSTALLED_APPS += ["django_extensions"]
```

## Explorar

```powershell
uv run manage.py show_urls                               # Todas as rotas
uv run manage.py list_model_info --model pedidos.Pedido  # Campos e métodos de um model
uv run manage.py show_template_tags                      # Tags e filtros disponíveis
uv run manage.py print_settings TEMPLATES                # Uma configuração
```

`print_settings` mostra também a `SECRET_KEY` e as senhas do banco. Peça sempre uma configuração
específica, nunca a lista inteira.

## Desenvolver

```powershell
uv run manage.py shell_plus                # Shell com os models importados
uv run manage.py shell_plus --print-sql    # Mostra o SQL de cada consulta
uv run manage.py runscript <nome>          # Roda scripts/<nome>.py, que define run()
```

## Sem o django-extensions

```powershell
uv run manage.py shell                     # Já importa os models
uv run manage.py check
uv run manage.py showmigrations
uv run manage.py sqlmigrate pedidos 0001   # SQL de uma migração
uv run manage.py diffsettings              # Também mostra segredos: não cole a saída
```
