# Evidência VTX-256 — ciclo de vida do cliente (2026-12-15)

## Aceite do mestre

> Cliente gerado recebe os documentos e o checklist cobre acessos, dados e
> código. Template pós-entrega: canal e SLA de suporte, manutenção técnica
> e revogação de acessos no encerramento.

Base: `main` em `834c629669d8e14713c240cf45575be8c9a36d68`. Antes, o
`docs/suporte.md` do template de projeto era um esboço de duas seções com o
offboarding numa única linha, os demais esqueletos traziam uma versão curta
sem manutenção técnica, e não existia checklist de encerramento separado
nem obrigação dele para perfil cliente.

## O que foi entregue

- `docs/suporte.md` completo nos quatro esqueletos (`projeto`, `api`,
  `site`, `web-next`): combinado com canal único, horário, nível, tempo de
  primeira resposta por severidade e horas incluídas a preencher na
  entrega (sem presumir cobertura 24×7 nem inventar compromisso), triagem
  SEV1/SEV2/SEV3, manutenção corretiva, adaptativa, perfectiva e
  preventiva com rotina mínima e ponteiro para o checklist.
- Novo `docs/checklist-encerramento.md` nos quatro esqueletos, na ordem
  segura preparação, dados, código, acessos e validação final: exportação
  confirmada pelo cliente e transferência do código antes de revogar
  acessos e rotacionar segredos; item sem aplicação exige `N/A` com
  justificativa objetiva; nenhum segredo ou dado pessoal é registrado.
- `scripts/validar_templates.py` passa a tratar o checklist como documento
  condicional obrigatório para perfil cliente, como já fazia com o
  suporte: cliente gerado sem o checklist falha fechado na validação.
- Versões individuais e inventário atualizados (projeto 1.2.0, api 1.9.0,
  site 1.3.0, web-next 1.5.0) e changelogs com a adoção manual em projetos
  já gerados, sem atualização automática.

## Evidência verificável

- `tests/test_vtx256_ciclo_vida_cliente.py` (novo): conteúdo de suporte e
  checklist nos quatro esqueletos, ordem dados/código antes de acessos,
  bootstrap dos quatro tipos gerando os dois documentos com contratos
  válidos e checklist ausente rejeitado para perfil cliente.
- `tests/test_validar_templates.py` atualizado para o novo documento
  condicional nos cenários de perfil cliente.
- Verificação local do produtor sobre os arquivos preparados: contratos
  `vtx-contract` únicos e coerentes com o perfil interno, links relativos
  existentes, inventário conferindo com os arquivos reais mais o checklist,
  versões coerentes e markdown sem linha em branco dupla nem espaço final.
  A suíte completa e o ruff rodam no CI do PR; o produtor não executou
  código do clone nesta sessão.

## Limites nomeados

- Valores de SLA, canal e horas são campos a preencher por contrato; este
  pacote não cria compromisso comercial nem preço (dependência externa já
  registrada na VTX-199).
- Projetos já gerados não são atualizados automaticamente; a adoção é
  manual, conforme os changelogs.
- Encerramento real com cliente, revogação em serviços de terceiros e
  exclusão de dados dependem de caso concreto e aprovação aplicável; aqui
  fica o procedimento e o checklist, sem executar nenhum deles.
