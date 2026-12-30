# Documentação

## Para começar

- [Primeiros passos](primeiros-passos.md): preparar a máquina, criar o `.env` e rotina de trabalho
- [Git Flow](git-flow.md): branches, pull requests, releases e hotfixes

## O painel

- [Painel administrativo](painel.md): o que foi feito com o Jazzmin, ícones, cores e traduções

## O banco de dados

- [Diagrama do banco](diagramas/banco-de-dados.excalidraw): classes, ER e tabelas em um só arquivo.
  Abra no [Excalidraw](https://excalidraw.com). É gerado por `uv run manage.py gerar_diagramas`; não
  edite à mão

## O bot

- [Visão geral](bot/README.md): o que o bot faz e as regras que valem em todos os fluxos
- [Fluxo de pedido](bot/fluxo-pedido.md): menu, catálogo, carrinho e pagamento
- [Catálogo](bot/catalogo.md): produtos, categorias, marcas, filtro e o que acontece ao apagar
- [Fluxo de status](bot/fluxo-status.md): consulta e página do pedido
- [Fluxo de novo endereço](bot/fluxo-endereco.md): cadastro pelo CEP
- [Decisões](bot/decisoes.md): o que está decidido, em aberto e fora do MVP

## O Claude no projeto

- [Estrutura](estrutura.md): cada arquivo, para que serve e o equivalente no repositório de referência
- [Skills](skills.md): os 18 guias e como chamá-los
- [Agents e commands](agents-e-commands.md): revisor de código, fluxo do Git e `/corrigir`
- [Hooks](hooks.md): o que roda sozinho durante o trabalho
- [Configurações](configuracoes.md): `CLAUDE.md`, `settings.json`, `pyproject.toml` e permissões
- [MCP](mcp.md): conectar o GitHub, o banco e outros serviços
- [Worktrees](worktrees.md): trabalhar em duas tarefas ao mesmo tempo
- [GitHub Actions](github-actions.md): revisão de PRs e rotinas, desligadas até você ativar

[Créditos](creditos.md)
