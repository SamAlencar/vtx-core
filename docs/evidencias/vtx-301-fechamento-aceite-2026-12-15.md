# VTX-301 — fechamento do aceite dos contratos condicionais

Data: 15/12/2026

## Aceite mestre

Dois perfis de projeto gerados em teste recebem os contratos aplicáveis;
o validador aponta omissões e aceita justificativas válidas de não
aplicável. Para arquitetura, plano, runbook, suporte e instruções,
campos obrigatórios por tipo, risco e etapa, com critério de não
aplicável, responsável, evidência e gate, preservando templates leves
quando o artefato não se aplica.

## Onde cada parte do aceite está coberta

- Perfil declarativo `docs/perfil-projeto.yaml` (tipo, risco, etapa) e
  contratos `vtx-contract` nos cinco documentos, nos quatro esqueletos
  (python, api, site, web-next): PRs #361, #368, #371, #376 e o
  incremento de suporte nos esqueletos web.
- Dois perfis gerados em teste: `test_dois_perfis_gerados_recebem_contratos_condicionais`
  (interno/baixo/planejamento e cliente/alto/operação) e
  `test_perfil_cliente_alto_operacao_recebe_contratos_nos_quatro_esqueletos`.
- Templates leves quando não se aplica: ausência física de runbook e
  suporte permitida no perfil interno
  (`test_ausencia_fisica_de_condicionais_e_permitida_no_perfil_interno`)
  e justificativa objetiva válida aceita sem erros.
- Validador aponta omissões: documento obrigatório ausente por
  risco/etapa/tipo, bloco de contrato ausente ou duplicado, campo
  obrigatório ausente por documento (responsável, evidência, gate),
  contrato divergente do perfil, aplicabilidade inválida ou
  não aplicável em documento obrigatório, justificativa ausente ou
  curta, perfil ausente ou com valor inválido e gate de segurança
  ausente em risco alto.
- Bootstrap só conclui após validar os contratos do destino
  materializado (`test_bootstrap_python_so_conclui_apos_validar_contratos`).

## Incremento deste fechamento

Testes de omissão que faltavam para a confirmação integral do aceite:
campo obrigatório ausente, divergência contrato × perfil,
aplicabilidade inválida e não aplicável em obrigatório, justificativa
curta rejeitada com a válida aceita, perfil ausente/inválido, bloco
duplicado e documento obrigatório ausente. Sem alteração do validador
nem dos templates: o comportamento já existia, faltava a evidência
automatizada.

## Checklist

- [x] Aceite mestre mapeado para testes existentes e novos.
- [x] Novos testes de omissão adicionados a `tests/test_validar_templates.py`.
- [x] Diário reconciliado; ROADMAP não editado manualmente.
- [ ] CI integral verde na HEAD exata deste PR.
- [ ] Revisão independente na HEAD exata e merge pelo verificador.
- [ ] Marcar VTX-301 como concluída após o merge, com ROADMAP
      regenerado pelo gerador oficial.

## Limites

Sem alteração em VTX-292, VTX-154, VTX-300, VTX-259 ou VTX-255. Sem
custo, publicação, segredo, dado pessoal ou decisão A2. Produtor não
mescla o próprio PR. Ruff e unittest locais não executados nesta
sessão; a evidência de execução é o CI na HEAD exata.
