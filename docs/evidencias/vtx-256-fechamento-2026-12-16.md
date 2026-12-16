# Evidência VTX-256 — fechamento formal (2026-12-16)

## Aceite do mestre

> Cliente gerado recebe os documentos e o checklist cobre acessos, dados e
> código. Template pós-entrega: canal e SLA de suporte, manutenção técnica
> e revogação de acessos no encerramento.

Base: `main` em `025e7a14ac569f8dc908ac7854ff098c3b60895a` (74 tarefas
pendentes no ROADMAP gerado). A entrega do aceite já estava na main e
registrada como `concluído` no diário `backlog/2026-12-15.yaml`, com
evidência em `docs/evidencias/vtx-256-ciclo-vida-cliente-2026-12-15.md`:
`docs/suporte.md` completo (canal único, horário, nível, tempo de primeira
resposta por severidade SEV1/SEV2/SEV3, horas incluídas, manutenção
corretiva/adaptativa/perfectiva/preventiva com rotina mínima) e
`docs/checklist-encerramento.md` (preparação, dados, código, acessos e
validação final, nesta ordem segura) nos quatro esqueletos (`projeto`,
`api`, `site`, `web-next`), com geração dos quatro tipos e checklist
ausente rejeitado para perfil cliente em
`tests/test_vtx256_ciclo_vida_cliente.py`.

## Lacuna fechada neste PR

- O mestre `backlog/projeto.yaml` seguia com a VTX-256 `a fazer`, defasado
  do status efetivo `concluído` do diário de 2026-12-15; reconciliado para
  `concluído`, sem mudar o status efetivo nem a contagem de pendentes.
- `scripts/validar_templates.py` já tratava suporte e encerramento como
  documentos obrigatórios para perfil cliente, mas só o checklist tinha
  teste de ausência. Novo
  `test_suporte_ausente_e_erro_para_perfil_cliente` prova o fail-closed
  também sem `docs/suporte.md`: cliente gerado sem canal/SLA registrado
  não valida.
- Diário `backlog/2026-12-16.yaml` com uma entrada da VTX-256.

## Verificação

- Conferência somente-leitura pela API sobre a main vigente: os oito
  documentos existem nos quatro esqueletos (checklist idêntico nos quatro;
  suporte com o mesmo conteúdo salvo o título do esqueleto), o validador
  marca `suporte` e `encerramento` como obrigatórios para
  `tipo_projeto: cliente` e o teste novo espelha o teste de ausência do
  checklist já verde no CI.
- Produtor operou só pela API, sem executar código de clone local; suíte
  completa e ruff rodam no CI do PR.
- ROADMAP somente pelo gerador oficial `scripts/gerar_roadmap.py`; como o
  status efetivo não muda, a paridade deve se manter — se o CI apontar
  divergência, o revisor regenera pelo gerador, nunca à mão.

## Limites nomeados

- Valores de SLA, canal e horas são campos a preencher por contrato; este
  pacote não cria compromisso comercial nem preço.
- Projetos já gerados não são atualizados automaticamente; a adoção é
  manual, conforme os changelogs dos templates.
- Encerramento real com cliente, revogação em serviços de terceiros e
  exclusão de dados dependem de caso concreto e aprovação aplicável; aqui
  fica o procedimento e o checklist, sem executar nenhum deles.
- Sem A2, custo, conta, segredo, dado pessoal ou publicação.
