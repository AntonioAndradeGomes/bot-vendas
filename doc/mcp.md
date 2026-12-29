# MCP

MCP é a forma de ligar o Claude a serviços externos, como o GitHub ou o banco. O projeto começa sem
nenhum: o `.mcp.json` está vazio. Os blocos prontos estão em `.mcp.example.json`.

## Ligar um serviço

1. Copie o bloco desejado de `.mcp.example.json` para dentro de `mcpServers`, no `.mcp.json`.
2. Defina as variáveis que ele usa, se houver.
3. Abra o Claude Code em um terminal novo, aprove o serviço e confira em `/mcp`.

| Serviço | Para que serve aqui | Precisa de |
|---|---|---|
| `github` | Issues e PRs. O `gh` já cobre as skills do projeto | Variável `GITHUB_PAT`, com um token do GitHub |
| `postgres` | Consultar tabelas e analisar consultas lentas | Postgres no projeto e a variável `BOT_VENDAS_DATABASE_URL` |
| `sentry` | Investigar erros de produção | Entrar na conta pelo `/mcp` |
| `notion` | Ler e escrever documentos | Entrar na conta pelo `/mcp` |

Para criar uma variável no Windows, só para o seu usuário:

```powershell
[Environment]::SetEnvironmentVariable("GITHUB_PAT", "seu-token", "User")
```

O Claude Code lê as variáveis do sistema. O `.env` do projeto não é carregado para o MCP.

## Cuidados

- Nunca escreva o token no `.mcp.json`, que vai para o Git. Use `${VARIAVEL}`.
- O bloco `postgres` usa o modo `restricted`, só de leitura. Aponte para o banco de desenvolvimento,
  nunca para o de produção.
- Dê ao token do GitHub acesso só a este repositório.

A referência traz também Jira, Linear, Slack e memória. Se um dia precisar, veja como conectar na
[documentação de MCP](https://code.claude.com/docs/en/mcp).
