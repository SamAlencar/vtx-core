# VTX-300 — auditoria de evidências da curadoria (lote 25)

Data: 15/12/2026  
Base de verificação: `67c197649fbf78cf429a22977c0dd0ad70d64a41`

## Escopo e método

Foram selecionados dez registros com `curadoria: pendente`, priorizando os três documentos de carga `prioritaria_enxuta` operacionais e, em seguida, documentos operacionais/sob demanda. A verificação foi documental e individual: conteúdo-fonte, registro do catálogo, proveniência declarada e referências locais. Não foram consultadas contas, permissões, credenciais, dados pessoais ou sistemas externos.

Critério de promoção: só preencher maturidade, proprietário e datas de revisão quando o próprio conteúdo ou evidência verificável demonstrar cada campo. Proveniência por PR, finalidade, papel citado ou cadência proposta não equivale a aprovação/maturidade, dono formal do documento ou data efetiva de revisão.

## Registros verificados individualmente

| Documento | Evidência encontrada | Lacuna que impede promoção |
|---|---|---|
| `knowledge/operacao/contas-de-servico.md` | Define menor privilégio, conta por projeto, A2 e referência ao mapa de acessos; catálogo mantém proveniência e classe operacional/prioritária. | Texto curto de regras, sem responsável formal pelo documento, aceite de maturidade ou data efetiva de revisão. |
| `knowledge/seguranca/auditoria-de-acessos.md` | Procedimento VTX-293 detalha escopo somente leitura, eventos, campos, cadência mensal proposta e limites; catálogo registra a origem/escopo. | Cadência é meta de processo, não revisão executada; não há proprietário formal nem aceite de maturidade/revisão. |
| `knowledge/seguranca/cofre-de-segredos.md` | Registra decisão A2 identificada e regras de armazenamento/manuseio de segredos. | Decisão de arquitetura não identifica dono documental nem data de revisão; não comprova operação ou maturidade do controle. |
| `knowledge/processos/porta-para-producao.md` | Descreve portões, responsabilidades produtor/revisor/verificador e limites A2; referências locais identificadas. | Papéis do fluxo não designam proprietário do documento; sem aceite formal de maturidade ou data de revisão. |
| `knowledge/processos/governanca-e-aprovacoes.md` | Define Samuel como autoridade decisória e matriz A0–A3; decisão e regras são explícitas. | Autoridade de aprovação não equivale a proprietário documental; sem registro de revisão/aceite deste documento. |
| `knowledge/processos/atualizacao-dependencias.md` | Define agrupamento, política de majors npm, CI e revisão independente; referencia configuração normativa. | Procedimento descreve papéis, não dono do documento; sem data de revisão e sem evidência de aceite de maturidade. |
| `knowledge/processos/pontos-de-aprovacao.md` | Distingue configuração-alvo do estado observado em 13/12/2026 e aponta dependência A2. | Data do estado observado não é data de revisão do documento; falta proprietário formal e aceite de maturidade. |
| `knowledge/processos/operacao-de-agentes.md` | Descreve camadas de contexto, responsabilidades e memória; conteúdo orienta operação. | Papéis citados não estabelecem dono documental; sem evidência explícita de revisão/aceite e data correspondente. |
| `knowledge/operacao/backup-e-restauracao.md` | Distingue ensaio local de backup externo real, define limites de custo e restauração. | Propostas de frequência/retenção não provam operação nem revisão; não há proprietário formal ou aceite de maturidade. |
| `knowledge/operacao/suporte-e-sla.md` | Define níveis, tempos, escopo, triagem e limites contratuais; explicita dependências comerciais externas. | Valores técnicos propostos não comprovam adoção/aceite; não há proprietário formal nem data efetiva de revisão. |

## Resultado

- Selecionados e verificados: **10/10**.
- Promovidos para curadoria completa: **0**.
- Mantidos explicitamente em `curadoria: pendente`: **10/10**.
- Campos não inferidos: maturidade, proprietário e datas de revisão.
- Contagem do catálogo permanece: **110 registros; 104 pendentes; 6 completos; 0 sem registro**.

A manutenção do estado pendente é resultado deliberado da verificação, não falha de execução. Para promover qualquer item, é necessária evidência adicional explícita de responsável documental, avaliação/aceite de maturidade e revisão datada. A proveniência histórica já registrada no catálogo foi preservada.

## Limites

Nenhum conteúdo-fonte ou metadado do catálogo foi promovido/alterado. Não houve acesso a segredos, consulta a contas reais, alteração de permissões, custo, deploy, publicação, decisão A2 ou alteração do ROADMAP. O trabalho não altera nem conclui VTX-010, VTX-293 ou outras frentes. A VTX-300 permanece parcial.
