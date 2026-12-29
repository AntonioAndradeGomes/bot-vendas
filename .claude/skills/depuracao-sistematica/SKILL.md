---
name: depuracao-sistematica
description: Método em quatro fases para achar a causa de um erro antes de corrigir. Use ao investigar bugs, testes falhando, exceções ou qualquer comportamento inesperado no site, no bot, no webhook ou no banco.
---

# Depuração sistemática

**Nenhuma correção antes de achar a causa.** Um remendo que some com o sintoma deixa o erro lá.

## 1. Reproduzir

- Leia a mensagem de erro e o traceback até o fim.
- Veja o que mudou: `git log --oneline -10` e `git diff`.
- Escreva um teste que falha do mesmo jeito. Se não conseguir reproduzir, junte mais dados antes de
  mexer no código.

## 2. Isolar

- Siga o dado de trás para a frente até o ponto em que ele fica errado.
- Divida o caminho ao meio: o problema está antes ou depois daqui?
- Em mensagens do WhatsApp, descubra primeiro onde parou:

| Pergunta | Onde olhar |
|---|---|
| O WAHA recebeu? | Log do contêiner e status da sessão |
| O webhook chegou? | Log do Django |
| Passou na assinatura e no filtro? | Resposta 401 ou mensagem ignorada |
| Em que passo a conversa estava? | Estado do cliente no banco |
| A resposta saiu? | Resposta do WAHA no envio |

## 3. Achar a causa

- Formule uma hipótese por vez e um teste que possa derrubá-la.
- Mude uma coisa só entre um teste e outro.
- A causa explica **todos** os sintomas. Se sobrou algum, continue.

## 4. Corrigir e confirmar

1. Corrija na causa, com a menor mudança possível.
2. Veja o teste da fase 1 passar.
3. Rode a suíte inteira, o Ruff e o Pyright.
4. Procure o mesmo erro em outros lugares.
5. Remova os logs e `breakpoint()` que você colocou.

## Ferramentas

```powershell
uv run pytest --pdb -x               # Abre o depurador no ponto da falha
uv run manage.py check               # Erros de configuração
uv run manage.py showmigrations      # Migrações pendentes
uv run manage.py shell               # Testar consultas
```

No código, `breakpoint()` pausa a execução. No navegador, `htmx.logAll()` mostra os eventos do HTMX.

## Suspeitos comuns

| Sintoma | Verifique |
|---|---|
| Formulário não salva | `is_valid()`, `form.errors`, `commit=False` sem `save()` |
| Erro 403 em POST | Token CSRF, no formulário ou no `hx-headers` |
| `TemplateDoesNotExist` | `templates/` em `TEMPLATES[0]["DIRS"]` |
| Página lenta | N+1: conte as consultas com `django_assert_max_num_queries` |
| Bot responde duas vezes | Mensagem repetida sem controle do `id`, ou `fromMe` sem filtro |
| Bot parou de responder | Sessão do WAHA caiu e pede o QR code |
| Horário errado | `TIME_ZONE`, ou `datetime.now()` no lugar de `timezone.now()` |
| Funciona no SQLite e falha no Postgres | Bloqueio, maiúsculas em filtros e tamanho dos campos |

## Quando parar

- Três correções sem sucesso: o problema provavelmente está no desenho, não na linha. Pare e converse
  com o usuário.
- "Deve funcionar agora" não é confirmação. Mostre o teste passando.
