# Modelos de skill

## Conhecimento: regras de um assunto

```markdown
---
name: calculo-de-frete
description: Regras de cálculo do frete. Use ao criar ou alterar frete, prazo ou área de entrega.
---

# Cálculo de frete

[A regra principal em uma frase.]

## Exemplo
[Código curto e correto, no estilo do projeto.]

## Armadilhas
- [O erro que já aconteceu e como evitar]
```

## Procedimento: passos em ordem

```markdown
---
name: publicar-versao
description: Publica uma versão nova. Use quando pedirem para publicar ou subir para produção.
disable-model-invocation: true
---

# Publicar uma versão

1. [Verificação antes de começar. Se falhar, pare e avise.]
2. [Comando exato]
3. [Como confirmar que deu certo]
4. [Como desfazer]
```

## Procedimento com caminhos diferentes

Ajude a escolher antes de detalhar:

```markdown
1. Descubra o tipo de mudança:
   - **Criar algo novo?** Siga "Criação".
   - **Alterar algo existente?** Siga "Alteração".
```

## Formato de resposta

- **Formato rígido** (é lido por um programa ou enviado ao cliente): mostre o modelo exato.
- **Formato flexível**: mostre um exemplo e diga o que pode variar.
- **Estilo**: dois ou três pares de entrada e saída ensinam mais que uma descrição.

## Descrições

| Fraca | Boa |
|---|---|
| Ajuda com pagamentos | Integração com o gateway de pagamento. Use ao criar cobranças Pix, tratar o webhook de pagamento ou investigar pagamento pendente ou recusado |
