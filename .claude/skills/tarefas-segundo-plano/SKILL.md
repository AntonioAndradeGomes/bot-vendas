---
name: tarefas-segundo-plano
description: Padrões para o que roda sozinho ou fora da requisição, como cancelar Pix vencido, reenviar mensagens e avisar a loja. Use ao criar tarefas agendadas, filas, comandos do manage.py ou ao trabalhar com Celery.
---

# Tarefas em segundo plano

## Qual ferramenta usar

A escolha ainda não foi confirmada pelo dono do projeto. A proposta para o MVP é **não usar Celery nem
Redis**: um comando do `manage.py` procura no banco o que precisa ser feito, a cada minuto. São poucas
tarefas, e o banco já guarda o que está pendente.

Antes de instalar Celery ou outra fila, pergunte ao usuário. O `django.tasks`, que vem no Django 6, só
define a interface: os backends que acompanham o Django servem para desenvolvimento e testes. Em
produção, ele exige um backend de terceiros.

## Regras que valem para qualquer ferramenta

- **Idempotência**: rodar duas vezes dá o mesmo resultado. Confira o estado antes de agir.
- **Passe o ID, não o objeto**: a tarefa busca o dado atual no banco.
- **Uma falha não derruba o resto**: trate item por item e registre o erro com o ID.
- **Repita só o que pode melhorar**: falha de rede, sim; dado inválido, não. Aumente o intervalo a cada
  tentativa e defina um limite.
- **Só avise depois de salvar**: use `transaction.on_commit()`.

## Padrão do MVP: comando que varre o banco

```python
import logging

from django.core.management.base import BaseCommand

from apps.pedidos.models import Pedido

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = "Cancela pedidos com Pix vencido. Pode rodar quantas vezes for preciso."

    def handle(self, *args: object, **options: object) -> None:
        for pedido in Pedido.objects.com_pix_vencido():
            try:
                if pedido.cancelar():
                    logger.info("Pedido %s cancelado por falta de pagamento", pedido.numero)
            except Exception:
                logger.exception("Falha ao cancelar o pedido %s", pedido.numero)
```

- O arquivo fica em `apps/<app>/management/commands/`.
- A lógica fica no model. O comando só percorre e registra.
- Para mensagens, grave o aviso em uma tabela junto com a mudança do pedido, e deixe o comando enviar.
  Se o WAHA cair, nada se perde.
- No Postgres, se houver mais de um processo, pegue os itens com
  `select_for_update(skip_locked=True)` dentro de uma transação.

## Se o projeto adotar Celery

- Tarefas em `apps/<app>/tasks.py`, com `@shared_task`.
- `autoretry_for`, `retry_backoff=True`, `retry_jitter=True` e `max_retries` para chamadas externas.
- Agendamentos em `beat_schedule`, no `config/celery.py`.
- No Windows, o worker precisa de `--pool=solo`:
  `uv run celery -A config worker -l info --pool=solo`.
- Chame a função direto nos testes, sem fila.

## Testes

Chame o comando com `call_command()` duas vezes e confirme que a segunda não muda nada. Teste também
um item que falha no meio da lista.
