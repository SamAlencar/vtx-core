# VTX-300 — auditoria de evidências da curadoria (lote 29)

Data: 15/12/2026  
Base de verificação: `bbed8871a7a8e4a58beaeab70237fea385a19ef1` (main após merge do PR #386)

## Escopo e método

Após os lotes 25–28, a classe operacional com curadoria pendente foi esgotada sem completar artificialmente o lote anterior com documentos de desenvolvimento. O próximo conjunto foi formado pelos dez primeiros registros ainda pendentes da classe `desenvolvimento`, na ordem do catálogo.

Os dez documentos foram lidos individualmente na base indicada. A proveniência registrada no catálogo foi confrontada com o histórico dos arquivos; os commits/PRs citados abaixo aparecem no histórico consultado. Todas as referências locais declaradas nos dez registros foram conferidas contra a árvore Git da mesma base e existem.

A auditoria distingue proveniência, conteúdo técnico e evidência de uso real. Um commit de criação/alteração, teste de contrato, checklist ou procedimento documentado não demonstra, por si só, maturidade aceita, proprietário documental ou revisão formal registrada no catálogo.

## Registros verificados individualmente

| Documento | Evidência observada na base | Lacuna que impede promoção |
|---|---|---|
| `knowledge/processos/pacote-de-contexto.md` | PR #177, merge `504fc34`. Especifica geração determinística por ID de tarefa, validação de papel/aceite/verificação/entregáveis/referências, limite de 2.000 bytes e saída somente leitura. Referencia implementação e testes. | A especificação e os testes referenciados comprovam contratos locais, mas não demonstram adoção sustentada, revisão formal do processo ou aceite de maturidade. Não há proprietário documental nem revisão datada no catálogo. |
| `knowledge/processos/cartao-de-partida.md` | PR #254, merge `7084565`. Define bootstrap, classificação A0–A3, atribuição pelo orquestrador, pacote de contexto, separação produtor/verificador e integração por Devi após CI e veredito na HEAD exata. | O cartão descreve regras; não comprova, sozinho, adoção integral e recorrente por todos os agentes nem aceite formal de maturidade. Faltam proprietário documental e revisão datada no catálogo. |
| `knowledge/processos/memoria-de-projeto.md` | PR #191, merge `e5420b3`. Define conteúdo mínimo da memória, fonte/data, substituição de fatos, checkpoint e validação de frescor/validade. | A especificação e os validadores referenciados não comprovam uso consistente, checkpoints reais ou revisão periódica concluída em todos os projetos. Faltam proprietário e aceite/revisão datados no catálogo. |
| `knowledge/processos/versionamento-templates.md` | PR #179, merge `18f8e02`. Define SemVer do conjunto compartilhado, changelog/migração, sincronização explícita e versionamento individual dos quatro esqueletos com inventário. | As regras e testes não demonstram aplicação consistente em todos os repositórios clientes nem sincronização real. Faltam proprietário documental e aceite/revisão datados no catálogo. |
| `knowledge/processos/onboarding-agente.md` | PR #149, merge `3dbd10a`. Roteiro conciso de onboarding com leitura de instruções, partida/doctor, roteamento, pacote de contexto, classificação A2/A3 e evidência de testes. | O roteiro e os testes de presença não comprovam onboarding real, conclusão por agentes ou avaliação de eficácia. Faltam proprietário documental e aceite/revisão datados no catálogo. |
| `knowledge/processos/orientacoes-agentes-ia.md` | PR #29, merge `dbc4a92`. Mapeia orientações recebidas, explicita que a mensagem de origem estava truncada e registra lacunas e encaminhamentos para tarefas existentes. | O próprio documento registra fonte incompleta e itens a revisar quando o texto integral estiver disponível. Não há prova de reconciliação posterior integral, proprietário documental ou aceite/revisão datados no catálogo. |
| `knowledge/processos/topologia-de-agentes.md` | PR #29, merge `dbc4a92`. Define orquestrador, executor e verificador com contexto limpo, critérios para agente versus subagente/ferramenta, perfis de modelo e limite WIP. | A arquitetura escrita e referências de teste não comprovam execução contínua de toda a topologia, separação efetiva em todos os fluxos nem aceite formal. Faltam proprietário e revisão datada no catálogo. |
| `knowledge/processos/fluxos/agente-ia.md` | PR #27, merge `7fc6c8e`. Descreve etapas e portões para projetos de agentes/IA embutida, com harness, evals, telemetria, privacidade e aprovações explícitas para escopo, custo, dados e produção. | É um fluxo de referência, não evidência de execução ponta a ponta, evals recorrentes ou operação de cliente. Faltam proprietário documental e aceite/revisão datados no catálogo. |
| `knowledge/processos/fluxos/mvp-poc.md` | PR #3, merge `21647ba`. Diferencia PoC, protótipo, MVP e piloto; exige hipóteses/critério prévios, timebox, medição e decisão explícita de continuar/pivotar/parar. | A metodologia não comprova experimentos executados, resultados medidos nem aceite de maturidade. As decisões e exposições previstas mantêm seus próprios portões; faltam proprietário e revisão datada no catálogo. |
| `knowledge/processos/fluxos/sistema-web-saas.md` | PR #3, merge `21647ba`. Define fluxo de requisitos, tenancy, arquitetura, fundação, incrementos, endurecimento e operação; explicita gates para escopo, custo, dados pessoais e produção. | O documento é orientação técnica, não prova de implantação, teste de isolamento em produção, backup/restauração operacional ou aceite de maturidade. Faltam proprietário documental e revisão datada no catálogo. |

## Resultado

- Selecionados e inspecionados: **10/10**.
- Promovidos para curadoria completa: **0**.
- Mantidos explicitamente em `curadoria: pendente`: **10/10**.
- Campos não inferidos: maturidade, proprietário, data e intervalo de revisão.
- Contagem antes e depois: **110 registros; 104 pendentes; 6 completos; 0 sem registro**.
- Referências locais verificadas: todas as referências declaradas nos dez registros existem na árvore da base.

Nenhum documento-fonte ou metadado do catálogo foi alterado. O resultado não equivale a certificação de qualidade, maturidade ou operação; proveniência é somente proveniência.

## Limites e governança

Sem A2 nova, alteração de decisão, custo, conta, credencial, segredo, dado pessoal, permissão, deploy ou publicação. Nenhuma conta, serviço ou sistema externo foi acessado. ROADMAP não foi editado manualmente; a validação de paridade cabe ao job oficial. VTX-300 permanece parcial porque os registros continuam sem evidência conjunta suficiente para promoção da curadoria. VTX-010 permanece parcial e fora do escopo.

Produtor não mescla.
