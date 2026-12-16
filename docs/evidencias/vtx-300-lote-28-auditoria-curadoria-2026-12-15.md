# VTX-300 — auditoria de evidências da curadoria (lote 28)

Data: 15/12/2026  
Base de verificação: `b844f9657c0ea0e66f2c2813f5ad62792227f50f` (main após merge do PR #384)

## Escopo e método

A consulta ao catálogo identificou sete registros ainda com `curadoria: pendente`, classe `operacional` e carga `sob_demanda` que não constam nos lotes 25, 26 ou 27. O conjunto restante elegível nesta classe contém sete registros; não foram acrescentados documentos de desenvolvimento nem repetidos itens já auditados para completar artificialmente dez.

Cada documento foi lido na base indicada. A proveniência declarada foi confrontada com o histórico do arquivo/commit disponível; as referências locais declaradas no catálogo foram consultadas na árvore da base e todas existem. A análise distingue conteúdo e evidência documental de operação real, aceite de maturidade, proprietário documental e revisão registrada no catálogo.

Critério de promoção: preencher somente metadados sustentados por evidência explícita e suficiente para cada campo. A existência de procedimento, decisão, checklist, teste sintético, commit ou data escrita no corpo não comprova automaticamente maturidade aceita nem proprietário documental.

## Registros verificados individualmente

| Documento | Evidência observada na base | Lacuna que impede promoção |
|---|---|---|
| `knowledge/ferramentas/comunicacao/google-workspace.md` | Ficha de comunicação e gestão Google/Grok Bot, com fluxos de Drive, Agenda, Meet, e-mail, segurança e decisão de manter o plano gratuito; histórico do arquivo aponta o commit `4391123`, que alterou a ficha. O texto contém uma revisão datada de 01/11/2026. | A ficha descreve configuração e uso pretendidos/declarados, mas não comprova conferência atual de permissões, execução sustentada dos fluxos nem aceite formal de maturidade. O catálogo não identifica proprietário documental; a data no corpo não substitui por si só o registro e aceite de revisão do catálogo. Não foram acessadas contas ou dados externos. |
| `knowledge/engenharia/pagamentos.md` | Registra decisão explícita de Samuel, em 23/10/2026, por Stripe como gateway principal e Mercado Pago como alternativa; descreve modo de teste, proteção de chaves, checkout hospedado, assinatura/idempotência de webhooks e limites para dinheiro real. | A decisão e o padrão técnico não comprovam integração operacional validada, teste ponta a ponta de eventos, conciliação ou operação em produção. O documento não identifica proprietário documental nem aceite de maturidade/revisão datados no catálogo. Nenhuma conta, chave ou modo live foi acessado ou ativado. |
| `knowledge/ferramentas/revisao-periodica.md` | Define revisão trimestral do catálogo (processo VTX-113) dentro da manutenção quinzenal, cinco eixos de conferência, metodologia, gatilhos extraordinários, varredura de recursos (VTX-129) e tratamento separado de pedidos A2. Referências de proveniência: VTX-113 e VTX-129. | O procedimento prescreve a cadência, mas não contém atas que comprovem ciclos trimestrais efetivamente executados, conferências de fontes oficiais ou cobertura do rodízio de recursos. Não há proprietário documental nem aceite de maturidade/revisão registrado no catálogo. |
| `knowledge/operacao/incidentes.md` | Runbook conciso com ações iniciais, três exemplos de incidentes (CI, painel e segredo exposto) e orientação para registrar causa, correção e prevenção. Proveniência: commit `c542841784184fbb1bd812409ebcb086f813db24`, que alterou o arquivo junto ao plano de operação e seus testes. | Não há registros de exercício, incidente real tratado, tempos de resposta, escalonamento testado ou revisão pós-incidente que demonstrem eficácia operacional. A existência do teste de operação do núcleo não é prova de exercício do runbook. Faltam proprietário e aceite/revisão datados no catálogo. |
| `knowledge/operacao/observabilidade.md` | Guia abrangente de logs, métricas, traces, SLOs, alertas, privacidade e metodologia por projeto. A seção VTX-179 descreve a implementação de telemetria local; o commit `17c38e6bffe0bcf2fafce5051ed9ec08e4d6e686` alterou o guia, código e testes de telemetria. | Código e testes comprovam comportamentos locais delimitados, não instrumentação ponta a ponta em produção, painéis e alertas ativos, donos de alerta, retenção validada ou exercício de resposta. O guia não tem proprietário documental nem aceite de maturidade/revisão datados no catálogo. Nenhum serviço externo foi ativado ou consultado. |
| `knowledge/processos/evals-agentes.md` | Documento define dimensões operacionais a observar (retrabalho de revisão, CI vermelho evitável, handoff incompleto e tarefa reaberta) e orienta registrar rodadas, causas e mudanças no processo. Proveniência: commit `1f0afe1f41db978e9b33836f1d8839c27cb17da6`, que alterou o documento junto ao plano e testes de processo/templates. | O texto é uma orientação breve; não define protocolo mensurável, amostra, baseline, limiares, cadência, resultados acumulados ou evidência de avaliação recorrente. Os testes do processo/templates não comprovam avaliação da operação de agentes. Faltam proprietário e aceite/revisão datados no catálogo. |
| `knowledge/seguranca/auditoria-de-skills.md` | Política VTX-223 detalha descoberta, pin por SHA, revisão independente de Markdown/scripts, licença, rede, escrita, dependências e escopo MCP. Proveniência: commit `dbc4a9219ca80b22be35bce61fb76b4a1ef26849`, que alterou o documento e orientações correlatas. | Checklist e exemplo não demonstram auditoria independente concluída para cada skill/regra/MCP efetivamente incorporado, com evidência de licença, pin, revisão integral, sandbox e NOTICE. O teste de governança referenciado não equivale a auditoria técnica de todos os terceiros. Faltam proprietário e aceite/revisão datados no catálogo. |

## Resultado

- Selecionados e inspecionados: **7/7**.
- Promovidos para curadoria completa: **0**.
- Mantidos explicitamente em `curadoria: pendente`: **7/7**.
- Campos não inferidos: maturidade, proprietário, data e intervalo de revisão.
- Contagem antes e depois: **110 registros; 104 pendentes; 6 completos; 0 sem registro**.
- Registros verificados: **7**; promovidos: **0**.

A seleção cobre todos os sete registros restantes encontrados com classe operacional e curadoria pendente fora dos lotes 25–27. Não se fabricou um décimo item nem se incluiu registro de desenvolvimento apenas para manter o tamanho histórico dos lotes.

## Referências locais conferidas

- Google Workspace: `knowledge/ferramentas/README.md`, `knowledge/processos/governanca-e-aprovacoes.md`.
- Pagamentos: `knowledge/ferramentas/pagamentos/stripe-mercado-pago.md`, `knowledge/processos/fluxos/sistema-web-saas.md`.
- Revisão periódica: `knowledge/ferramentas/README.md`, `knowledge/processos/operacao-de-agentes.md`.
- Incidentes: `docs/planos/2026-12-12-operacao-nucleo.md`, `tests/test_operacao_nucleo.py`, `knowledge/operacao/backup-e-restauracao.md`.
- Observabilidade: `core/agente/telemetria.py`, `tests/test_telemetria.py`, `knowledge/operacao/devops-sre.md`.
- Evals de agentes: `docs/planos/2026-12-12-processo-templates.md`, `tests/test_processo_templates.py`, `knowledge/processos/auditoria-periodica.md`.
- Auditoria de skills: `knowledge/processos/porta-para-producao.md`, `knowledge/processos/orientacoes-agentes-ia.md`, `tests/test_instrucoes_governanca.py`.

## Limites e governança

Nenhum documento-fonte ou metadado do catálogo foi alterado. Sem A2 nova, alteração de decisão, custo, conta, credencial, segredo, dado pessoal, permissão, deploy ou publicação. Nenhuma conta, serviço ou sistema externo foi acessado. Não foi executada auditoria de terceiros nem operação real de incidentes/observabilidade. VTX-300 permanece parcial; os sete registros seguem pendentes. VTX-010 permanece parcial e fora do escopo. ROADMAP não foi editado manualmente; a validação de paridade cabe ao job oficial de qualidade.

Produtor não mescla.
