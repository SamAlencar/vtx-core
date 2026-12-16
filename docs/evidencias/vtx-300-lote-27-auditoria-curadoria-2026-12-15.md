# VTX-300 — auditoria de evidências da curadoria (lote 27)

Data: 15/12/2026  
Base de verificação: `a65ad3dd512ecb4e5079b8df3d374afa709f50b3` (main após merge do PR #383)

## Escopo e método

Foram selecionados dez registros existentes com `curadoria: pendente`, ainda não auditados nos lotes 25 e 26, priorizando registros classificados como operacionais e carga sob demanda. A inspeção individual confrontou conteúdo-fonte, evidência de proveniência declarada no catálogo, limites expressos no documento e referências locais. Todas as referências declaradas para os dez registros foram consultadas na árvore da base; nenhuma referência ausente foi encontrada.

Critério de promoção: só preencher maturidade, proprietário e datas de revisão quando houver evidência explícita e suficiente para cada campo. Proveniência histórica, decisão de escopo, autoria de orientação, checklist, teste estático ou descrição de procedimento não equivalem, por si sós, a aceite de maturidade, proprietário documental ou revisão datada.

## Registros verificados individualmente

| Documento | Evidência encontrada | Lacuna que impede promoção |
|---|---|---|
| `knowledge/seguranca/lgpd-compliance.md` | Guia técnico VTX-031 cobre inventário e base legal no PRD, direitos do titular, retenção/eliminação, segurança, incidentes, transferência internacional e uso de LLM. Declara expressamente que não é parecer jurídico e que decisões legais e contratuais do cliente dependem de A2. Proveniência: PR #63, merge `b1a28d2`. | O guia e o exemplo do med-hub não comprovam inventário/base legal preenchidos e aceitos para cada projeto, DPA firmado ou execução de direitos/expurgo. Não há proprietário documental nem aceite/revisão datados no catálogo. |
| `knowledge/gestao/gestao-de-projetos.md` | Guia VTX-029 define plano de base, status semanal, registro de riscos, pedidos de mudança e comunicação externa redigida pelo agente e enviada por Samuel. Inclui exemplo de acompanhamento do piloto med-hub. Proveniência: PR #64, merge `a1306c4`. | O exemplo e o procedimento não demonstram cadência sustentada de status e gestão de riscos em projetos reais, nem aceite operacional do guia. Faltam proprietário documental e aceite/revisão datados. |
| `knowledge/gestao/estimativas.md` | Guia VTX-030 descreve estimativa por throughput, dias ativos, espera e P85; registra medições históricas datadas de 05/12/2026 e retroteste da previsão. A previsão do med-hub tem critério de calibração cujo resultado depende do aceite futuro do incremento. Proveniência: PR #65, merge `64d518d`. | Os dados são uma linha de base histórica e o próprio documento mantém pendente a calibração do caso med-hub. Não comprovam revisão atual nem aceitação do método após o resultado real; faltam proprietário e datas de revisão no catálogo. |
| `knowledge/processos/scrum-kanban-agentes.md` | Processo VTX-012 define WIP, throughput, tempo de ciclo, eventos assíncronos, Definition of Done e portões de integração, incluindo a regra de que o autor não integra o próprio trabalho. Proveniência: PR #217, merge `81c9d7d`. | A existência do processo não comprova aplicação contínua da cadência, medição regular das métricas ou aceite formal do documento. Faltam proprietário documental e aceite/revisão datados. |
| `knowledge/seguranca/lgpd-por-projeto.md` | Extensão orienta registrar, por projeto, finalidade, base legal, dados tratados, localização, acessos, retenção e exclusão; condiciona o tratamento à existência desse registro. Proveniência: PR #148, merge `fe1f443`. | O documento é uma orientação curta; não contém registros preenchidos de projetos que demonstrem aplicação e aceite. Não há proprietário documental nem aceite/revisão datados. |
| `knowledge/operacao/contas-e-acessos.md` | Inventário lista contas/serviços, dono declarado, finalidade, local do acesso e estado da evidência. O próprio texto ressalva que não substitui conferência de permissões ativas e identifica permissões ainda não verificadas. Proveniência: PR #246, merge `7ef67af`. | O inventário documental não comprova auditoria das permissões efetivas nas plataformas, por repositório, conta ou pasta. Não foram consultados segredos nem credenciais. Faltam proprietário documental e aceite/revisão datados. |
| `knowledge/engenharia/ia/medicao-tokens-byok.md` | Guia VTX-149 descreve metadados mínimos por execução, franquia e BYOK. A evidência e os testes cobrem funções de domínio, validação e criptografia local com chave efêmera. Proveniência: PR #347, integrado. | O próprio documento exclui adaptador real de usage, persistência transacional/RLS, entitlement Premium operacional, vault/KMS, rotação, provedor e cobrança. Testes puros não comprovam operação integrada. Faltam proprietário documental e aceite/revisão datados. |
| `knowledge/seguranca/sandbox-codigo-ia.md` | Documento VTX-147 especifica perfil Docker restritivo. PR #311 criou o perfil documental; PR #331 ampliou testes estáticos; PR #340 adicionou runner com Docker simulado. O texto distingue explicitamente prescrição de isolamento real. | Não há ensaio com Docker Engine e imagem digestada aprovada, teste de escape, acesso à rede/arquivo-canário/outro projeto ou imposição do perfil no Cursor/VS Code. VTX-147 permanece parcial. Faltam proprietário documental e aceite/revisão datados. |
| `knowledge/seguranca/desenvolvimento-seguro.md` | Guia VTX-020 organiza práticas SSDF/OWASP/ASVS, controles por fase, checklist de PR e exemplo de job de segurança. Proveniência: PR #22, merge `4eea6e9`. | O guia e o exemplo de workflow não comprovam execução uniforme dos controles em todos os repositórios, tratamento de achados ou aceite operacional global. Faltam proprietário documental e aceite/revisão datados. |
| `knowledge/ferramentas/radar.md` | Registra decisões atribuídas explicitamente a Samuel em 23 e 24/10/2026, critérios de licença, uso interno, telemetria e restrição de custos, além de avaliações individuais de ferramentas. | As decisões históricas e avaliações registradas não comprovam reavaliação periódica atual nem adoção/validação operacional dos itens. A autoria das decisões não substitui proprietário documental; faltam aceite e revisão datados no catálogo. |

## Resultado

- Selecionados e inspecionados: **10/10**.
- Promovidos para curadoria completa: **0**.
- Mantidos explicitamente em `curadoria: pendente`: **10/10**.
- Campos não inferidos: maturidade, proprietário e datas de revisão.
- Contagem antes e depois: **110 registros; 104 pendentes; 6 completos; 0 sem registro**.

A permanência em curadoria pendente é deliberada: as fontes demonstram conteúdo, decisões ou proveniência, mas não comprovam em conjunto os metadados exigidos para promoção. Nenhum documento-fonte ou metadado do catálogo foi alterado.

## Limites

Sem A2 nova, alteração de decisão, custo, conta, credencial, segredo, dado pessoal, permissão, deploy ou publicação. A leitura dos documentos de LGPD, contas e BYOK não executou operações em sistemas externos. VTX-147 e VTX-149 permanecem nos estados registrados em seus respectivos backlogs; nenhuma dessas frentes foi concluída ou alterada. ROADMAP não foi editado manualmente. VTX-010 permanece parcial e fora do escopo. VTX-300 permanece parcial.

## Sincronização da branch

Após a auditoria, a branch foi sincronizada com a `main` em `a6993238a530fb36b1d887d89464d523303a0dbb` por merge commit `3df69cd644cd9c2d2811245c0150d621c0849a5d`. A base histórica da verificação dos dez registros permanece `a65ad3dd512ecb4e5079b8df3d374afa709f50b3`; a sincronização não alterou o escopo nem as contagens da auditoria.
