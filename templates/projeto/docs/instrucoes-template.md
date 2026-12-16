# Instruções complementares do template Python

Este documento complementa as [instruções gerais de uso](instrucoes-de-uso.md) com os contratos específicos do esqueleto Python. O perfil deve refletir o projeto real; não inferir risco ou aplicabilidade por conveniência.

## Antes de iniciar

1. Revise `perfil-projeto.yaml` com tipo, risco e etapa reais.
2. Leia arquitetura, plano, runbook e suporte conforme os gates indicados em cada documento.
3. Se um documento estiver marcado como não aplicável, preserve a justificativa e reavalie quando tipo, risco ou etapa mudar.
4. Não inicie operação nem assuma compromisso de suporte enquanto os artefatos condicionais estiverem pendentes.

## Handoff

O responsável confirma o perfil, as evidências e os gates antes de delegar tarefas. Mudanças no perfil exigem atualização dos contratos correspondentes e execução de `scripts/validar_templates.py` no vtx-core.

<!-- vtx-contract
tipo_projeto: interno
risco: baixo
etapa: planejamento
aplicabilidade: aplicavel
responsavel: Orquestrador
evidencia: Perfil declarativo, PRD, arquitetura e plano versionados.
gate: Handoff conferido e revisão independente antes da integração.
-->
