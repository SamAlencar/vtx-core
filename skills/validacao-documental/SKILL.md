---
name: validacao-documental
description: Use quando a mudança toca backlog, ROADMAP, INDEX, catálogo ou links Markdown, para validar a consistência documental e regenerar o ROADMAP somente pelo gerador oficial.
---

# Validação documental

## Quando usar

PR que altera `backlog/`, `knowledge/INDEX.md`,
`knowledge/catalogo.yaml`, `knowledge/roteamento.json` ou qualquer
documento com links relativos.

## Comandos (na raiz do repositório)

```bash
python scripts/validar_backlog.py
python scripts/verificar_links.py
python scripts/validar_index.py
python scripts/validar_catalogo.py
```

Se status, título ou entregável de tarefa mudou, regenere o
ROADMAP pelo gerador oficial e inclua o resultado no mesmo PR:

```bash
python scripts/gerar_roadmap.py
```

## Como ler a saída

- Cada validador falha fechado: erro nomeia arquivo e campo;
  corrija a fonte, nunca o validador para aceitar o erro.
- `knowledge/ROADMAP.md` é arquivo gerado: edição manual é
  recusada em revisão. Sem mudança de status/título/entregável, o
  gerador produz o mesmo arquivo e o ROADMAP fica fora do diff.
- Documento novo em `knowledge/` precisa de registro no catálogo e,
  se roteável, entrada em `roteamento.json` com intenção simulada;
  senão, exclusão justificada.

## Limites

- Validação documental não comprova o conteúdo: aceite continua
  sendo o da tarefa, com evidência própria.
- Não altere contagens em diário ou evidência por presunção:
  reporte o número que o gerador e os validadores imprimirem.
