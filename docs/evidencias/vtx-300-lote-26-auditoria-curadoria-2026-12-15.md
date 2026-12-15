# VTX-300 — auditoria de evidências da curadoria (lote 26)

Data: 15/12/2026  
Base de verificação: `54212ec871af5d1638cc08cd5e75e997c6e4ae31` (main após merge do PR #381)

## Escopo e método

Foram selecionados dez registros existentes com `curadoria: pendente`, após o lote 25, priorizando registros operacionais ainda não verificados. A inspeção foi individual: conteúdo-fonte, metadados do catálogo, proveniência declarada e referências catalogadas. A existência das referências será verificada pelo teste de contrato na CI. Nenhum documento-fonte foi editado.

Critério de promoção: só preencher maturidade, proprietário e datas de revisão quando cada campo tiver evidência explícita. Proveniência histórica, papel citado, finalidade, política escrita ou data mencionada em contexto diferente não equivalem a aceite de maturidade, proprietário documental ou data efetiva de revisão.

## Registros verificados individualmente

| Documento | Evidência encontrada | Lacuna que impede promoção |
|---|---|---|
| `knowledge/processos/fluxo-entre-agentes.md` | SOP descreve passagem por artefatos, responsabilidade por etapa, revisão independente, portões de CI e controle humano. Catálogo aponta PR #220, merge `661e96a`, e referências ao teste de fluxo, porta para produção e backlog. | O SOP descreve papéis e autoridade, não proprietário formal do documento nem aceite de maturidade/revisão. A menção a VTX-010 não altera seu estado parcial. |
| `knowledge/processos/metricas-software-house.md` | Define indicadores por PR e revisão mensal para converter piora em tarefa; proveniência declarada no PR #150, merge `7fc3e09`, com teste e plano PP4 referenciados. | Não há série de medições ou evidência de execução da rotina; não identifica proprietário documental, aceite de maturidade ou data efetiva de revisão. |
| `knowledge/processos/reducao-de-aprovacoes.md` | Recomenda preparar alterações antes da escrita, agrupar tarefas e preservar A2/revisão independente; origem declarada no PR #150, merge `7fc3e09`. | Recomendações não demonstram redução medida de aprovações nem execução sustentada; faltam proprietário documental e aceite/revisão datados. |
| `knowledge/processos/handoff.md` | Define payload YAML estrito, campos obrigatórios, evidências tipadas, validador e limites explícitos de governança; origem declarada no PR #271, merge `9cca00b`, com schema, script e teste referenciados. | O contrato e o teste estrutural não demonstram adoção operacional nem designam proprietário documental; não há aceite de maturidade ou revisão datada no catálogo. |
| `knowledge/processos/fluxos/triagem.md` | Descreve sete tipos de projeto, perguntas ordenadas, tratamento de projetos híbridos, riscos e ficha de triagem; origem declarada no PR #27, merge `7fc6c8e`. | Exemplos e procedimento não comprovam uso real/aceite em projetos nem proprietário documental ou revisão formal datada. |
| `knowledge/operacao/hospedagem-por-cliente.md` | Política define conta de produção do cliente, limites de A2, separação de segredos e opções de hospedagem; origem declarada no PR #26, merge `8b67e78`, com runbook e fichas de provedores referenciados. | Limites e consultas de provedores no texto têm datas de outubro/2026 e exigem atualização antes de servir como estado atual; não há proprietário documental ou aceite/revisão datados. |
| `knowledge/operacao/devops-sre.md` | Guia cobre IaC, SLI/SLO, ambientes, migrações, segredos, rollback e postmortem; origem declarada no PR #45, merge `9d6748c`, com ajuste posterior no PR #75, merge `cd8d731`. | Descrição de práticas e metas não comprova implantação/medição operacional; referências não substituem proprietário formal nem aceite de maturidade/revisão. |
| `knowledge/processos/fluxos/manutencao-evolucao.md` | Fluxo define tipos de manutenção, diagnóstico antes da estimativa, testes de caracterização, mudanças reversíveis e linha de base; origem declarada no PR #45, merge `9d6748c`. | O procedimento não traz evidência de execução de diagnóstico/linha de base em caso real, proprietário documental ou aceite/revisão datados. |
| `knowledge/seguranca/supply-chain.md` | Política especifica search-first, origem/licença, leitura de instaladores, pins/lockfiles, SBOM quando aplicável, NOTICE e varreduras; origem declarada no PR #127, merge `326e6f5`, com validador e testes referenciados. | A política não é evidência de SBOM ou varredura executada para uma entrega específica; não identifica proprietário formal nem aceite/revisão datados. |
| `knowledge/seguranca/isolamento-clientes.md` | ADR registra decisão A1 de um repositório por cliente, data de 24/11/2026, limites para `projects/` e consequências; origem declarada no PR #22, merge `4eea6e9`, com template, README e teste referenciados. | A decisão e a data do ADR não comprovam aplicação efetiva em todos os repositórios nem substituem proprietário documental e aceite formal de maturidade/revisão no catálogo. |

## Resultado

- Selecionados e inspecionados: **10/10**.
- Promovidos para curadoria completa: **0**.
- Mantidos explicitamente em `curadoria: pendente`: **10/10**.
- Campos não inferidos: maturidade, proprietário e datas de revisão.
- Contagem antes e depois: **110 registros; 104 pendentes; 6 completos; 0 sem registro**.

A permanência em curadoria pendente é deliberada: as fontes disponíveis demonstram conteúdo e proveniência, mas não comprovam em conjunto os metadados exigidos para promoção. As referências existentes no catálogo foram preservadas e são verificadas pelo teste de contrato deste lote.

## Limites

Nenhum documento-fonte ou metadado do catálogo foi promovido/alterado. Não houve acesso a credenciais, contas, permissões, dados pessoais ou sistemas externos; nenhum custo, deploy, publicação ou decisão A2 foi executado. ROADMAP não foi editado. VTX-010 permanece parcial e não foi alterada nem concluída; VTX-293 e outras frentes também ficaram fora do escopo. A VTX-300 permanece parcial.
