# Evidência de simulações do protocolo search-first (VTX-267)

- Data: 2026-12-13
- Escopo: três simulações locais para validar o fluxo de decisão; não são adoções novas nem benchmark de desempenho.
- Método: consultar primeiro artefatos locais e catálogo; eliminar candidato sem licença antes de qualquer obtenção/execução.
- Segurança: nenhum repositório externo foi clonado, instalado ou executado; nenhuma credencial ou serviço pago foi usado.

## 1. Biblioteca comum: validação de schema para API

- Necessidade simulada: validar entrada e saída de endpoint HTTP.
- Busca 1 — template/módulo VTX: `templates/api/package.json` já declara `zod` e `zod-openapi`; o template usa schemas Zod como fonte do contrato OpenAPI.
- Busca 2 — catálogo adotado: não foi necessário introduzir outra biblioteca para o caso; o próprio template fornece a implementação de referência.
- Decisão: reutilizar o padrão já existente no template API; não adicionar dependência nem copiar código externo.
- Classificação: A0 (reuso do padrão local existente).
- Evidência: `templates/api/package.json`, `templates/api/src/contrato/schemas.ts` e `knowledge/tecnologia/design-de-apis.md`.

## 2. Skill ou MCP: diagrama editorial para ADR

- Necessidade simulada: produzir um diagrama editorial autocontido para documentação técnica.
- Busca 1 — skill local: `.cursor/skills/diagramas/SKILL.md` já descreve o caso de uso e o formato de saída.
- Auditoria: licença MIT declarada, pin `7a12007`, com `LICENSE` e `NOTICE.md` no diretório da skill; a própria instrução proíbe executar scripts do repositório de origem.
- Busca 2 — MCP: não é necessário MCP para este caso; o fluxo existente é local e baseado em arquivos.
- Decisão: reutilizar a skill local fixada; não instalar MCP nem executar código de terceiro.
- Classificação: A0 (reuso de recurso local já adotado).
- Evidência: `.cursor/skills/diagramas/SKILL.md`, `.cursor/skills/diagramas/LICENSE` e `.cursor/skills/diagramas/NOTICE.md`.

## 3. Candidato sem licença: Vercel Agent Skills

- Necessidade simulada: localizar skills React/Next.js para complementar um projeto.
- Busca 1 — template VTX: conferir primeiro as regras e exemplos já existentes em `templates/web-next/` e `knowledge/tecnologia/frontend-web.md`.
- Busca 2 — catálogo: o registro `vercel-agent-skills` declara licença não declarada e orienta não copiar sem licença clara.
- Eliminação: falha no critério obrigatório de licença; não pontuar os demais critérios nem avançar para clone, instalação ou execução.
- Decisão: rejeitar o candidato e permanecer com o template e as regras locais existentes. Nenhum código externo foi obtido ou executado.
- Classificação: A3 para a ação proibida de copiar sem licença; a decisão efetiva foi não adotar.
- Evidência: `knowledge/ferramentas/recursos.yaml` (registro `vercel-agent-skills`) e `knowledge/processos/busca-de-repositorios.md`.

## Resultado

As três simulações terminam com uma decisão rastreável: reutilizar o template, reutilizar uma skill local licenciada e rejeitar um candidato sem licença. O protocolo e o prompt não autorizam instalação, execução, credencial nova, gasto ou escrita externa; decisões A2 continuam paradas para aprovação do Samuel.
