---
name: "buscar-repositorio"
description: "Procurar repositório ou biblioteca que ajude na tarefa, seguindo o protocolo search-first"
agent: "agent"
---

# Buscar repositório

Entradas: o problema da tarefa, a stack e as restrições.

1. Leia `knowledge/processos/busca-de-repositorios.md`.
2. Procure nesta ordem: template VTX, catálogo adotado, documentação oficial, candidato externo.
3. Elimine rápido quem não tem licença, está abandonado ou pede script opaco.
4. Pontue os sobreviventes e apresente no máximo 3, com licença, pin sugerido, riscos e custo de remoção.
5. Não instale nada sem classificação A0 a A3 registrada; A2 para e pede ao Samuel.
6. Use as simulações em `docs/auditorias/vtx-267-simulacoes-search-first.md` como exemplos do protocolo; elas não autorizam executar código de terceiros.

Pare e peça aprovação ao Samuel (A2) para custo, licença restritiva, credencial ou escrita externa. Este prompt não autoriza merge, deploy nem gasto.


## Handoff de recomendações
A pesquisa retorna recomendações ao solicitante e não delega instalação. Se avaliação, implementação ou adoção for transferida a outro agente, anexe payload conforme `knowledge/processos/handoff.schema.json` e valide com `python scripts/validar_handoff.py caminho/do-handoff.yaml`. A pesquisa não autoriza instalação nem substitui aprovação A2.
