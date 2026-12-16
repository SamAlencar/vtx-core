# VTX-300 — auditoria de evidências da curadoria (lote 34)

Data: 15/12/2026  
Base de verificação: `bc7d55c802375ba2647174f335e1f9ddb864c421` (merge do PR #395, lote 33)

## Escopo e método

Após o lote 33, foram auditados os nove próximos registros de desenvolvimento com `curadoria: pendente` relativos às fichas de ferramentas. O lote não foi completado artificialmente com registros de outra classe ou de outra frente. O documento BIM/IFC seguinte no catálogo está ligado à frente F13/piloto e ficou fora deste incremento da VTX-300.

Os nove documentos foram lidos individualmente na base indicada. A proveniência foi confrontada com os commits e seus arquivos alterados; as referências locais declaradas no catálogo foram verificadas pelo teste contratual contra a árvore do repositório.

A auditoria distingue a existência e a proveniência da ficha de evidência de uso real, adoção sustentada, aceite em projeto, atualização de condições comerciais, propriedade documental e revisão formal.

## Registros verificados individualmente

| Documento | Proveniência conferida | Evidência observada | Lacuna que impede promoção |
|---|---|---|---|
| `knowledge/ferramentas/backend/appwrite.md` | Commit `f7c94d930934774c1508a2526c5055be2565d51b`, que adicionou a ficha. | Alternativas ao Supabase, limites de planos, regiões, permissões, chaves, self-host, integração MCP e checklist; a própria ficha mantém Appwrite como alternativa não adotada. | Não há projeto VTX aceito com Appwrite nem evidência de operação, backup e permissões em uso. Preços/limites foram registrados em 29/10/2026; falta revalidação atual, proprietário documental e revisão datada no catálogo. |
| `knowledge/ferramentas/backend/firebase.md` | Commit `36b5bb17424dadd147ed351b14783d3d5b6f90b9`, que adicionou a ficha. | Compara Firebase e Supabase, descreve Spark/Blaze, Firestore, FCM, Security Rules, App Check, Emulator Suite e restrições de custo. | Não há evidência de aplicação aceita em projeto VTX, testes de regras ligados a um produto ou operação sustentada. A referência de preços/cotas é de 30/10/2026; faltam revalidação, proprietário e revisão formal no catálogo. |
| `knowledge/ferramentas/backend/supabase.md` | Commit `d721845fcffcc73d8035067dfeeabc855074d6a1`, que adicionou a ficha. | Registra Supabase como backend padrão, RLS, migrações, regiões, backup, MCP somente leitura e referência ao ADR do med-hub. | A adoção declarada e o ADR citado não demonstram, por si, cobertura de RLS, restauração testada e operação sustentada em projetos concluídos. Preços/limites foram conferidos em 28/10/2026; faltam evidência consolidada, proprietário e revisão datada. |
| `knowledge/ferramentas/ci-cd/cloudflare.md` | Commit `6e178a898b9184446533d3f0efb5aed11fbf345d`, que adicionou a ficha. | Descreve DNS, CDN/WAF, Pages/Workers, Access, Turnstile, limites Free, controles de segurança e fluxo por PR. | Recomendação documental não comprova zonas, regras, aplicações ou deploys aceitos e operados. Cotas e preços foram registrados em 31/10/2026; falta revalidar condições, titularidade documental e revisão formal. |
| `knowledge/ferramentas/ci-cd/docker.md` | Commit `6e178a898b9184446533d3f0efb5aed11fbf345d`, que adicionou a ficha. | Cobre Engine/Compose, alternativas, licença do Desktop, imagens, BuildKit, GHCR, varredura Trivy e práticas de segurança. | Não há evidência conjunta de imagens versionadas, varredura e execução reproduzível aceitas em projetos reais. Condições de licença e limites foram conferidos em 31/10/2026; faltam revalidação, proprietário e revisão formal. |
| `knowledge/ferramentas/ci-cd/github-actions.md` | Commit `d721845fcffcc73d8035067dfeeabc855074d6a1`, que adicionou a ficha. | Documenta uso de repositórios e Actions, permissões mínimas, CI, automações, alternativas locais e restrições de plano. | O CI deste repositório não prova configuração e manutenção consistentes nos repositórios de clientes, nem resultados operacionais medidos. Os limites de conta/plano são de 28/10/2026; faltam revisão atual, proprietário e intervalo formal. |
| `knowledge/ferramentas/design/figma.md` | Commit `4391123e49c6acd3a9234fc0049803413853c5a4`, que adicionou a ficha. | Registra plano Starter, limites de arquivos e chamadas MCP, handoff de frames, tokens, alternativas e cuidados com dados. | A conexão e a descrição do plano não comprovam handoff atual de telas aceitas, uso recorrente ou validação com usuários. Os dados de conta/limites são de 01/11/2026; faltam revalidação, proprietário e revisão datada. |
| `knowledge/ferramentas/hospedagem/vercel.md` | Commit `8b67e788f4fbba68409a3ba0c6e88dd048ba00ff`, que atualizou a ficha no contexto da política de hospedagem por cliente. | Explicita restrição não comercial do Hobby, condições do Pro, alternativas, regiões, previews, segredos e limites de uso. | A ficha permanece em avaliação e não apresenta evidência de decisão/implantação aceita por tipo de produto. Preços e cotas foram registrados em 27/10/2026; falta revalidação, proprietário e revisão formal. |
| `knowledge/ferramentas/ia-dev/cursor.md` | Commit `f7c94d930934774c1508a2526c5055be2565d51b` (criação) e `16d411d82e1b39a481ddb88c4107a4b8ad3af44d` (atualização da ficha e das regras de tokens). | Descreve IDE, agentes locais/CLI/Cloud Agents, regras, skills, MCP, restrições de custo e política de uso local. | O status adotado e a política documentada não demonstram métricas atuais de uso, eficácia ou revisão independente das regras em todos os projetos. Informações de plano/conta foram conferidas em 29/10/2026; faltam revalidação, proprietário e revisão formal. |

## Resultado

- Selecionados e inspecionados: **9/9**.
- Promovidos para curadoria completa: **0**.
- Mantidos explicitamente em `curadoria: pendente`: **9/9**.
- Campos não inferidos: maturidade, proprietário, data e intervalo de revisão.
- Proveniência: sete commits distintos conferidos pelos arquivos alterados; para Cursor, criação e atualização foram verificadas separadamente.
- Referências locais: preservadas e verificadas pelo teste contratual contra a árvore do repositório.
- Contagem antes e depois: **110 registros; 104 pendentes; 6 completos; 0 sem registro**.

Status de adoção (`adotado`, `recomendado`, `em avaliação` ou `não adotado`) não foi convertido em maturidade de curadoria. Datas de conferência de preços, cotas e planos não foram tratadas como prova de atualização na data desta auditoria.

Nenhum documento-fonte ou metadado do catálogo foi alterado. Não foram consultadas contas, serviços externos, credenciais ou ambientes de clientes.

## Limites e governança

Sem A2 nova, custo, conta, credencial, segredo, dado pessoal, permissão, deploy ou publicação. ROADMAP não foi editado manualmente; a paridade cabe ao gerador oficial. VTX-300 permanece parcial porque os nove registros continuam sem evidência conjunta suficiente para promoção da curadoria. VTX-010 permanece parcial e fora do escopo.

Testes locais não foram executados nesta sessão via API; aguardar CI integral e revisão independente na HEAD exata.

Produtor não mescla.
