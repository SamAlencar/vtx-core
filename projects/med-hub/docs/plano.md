# Plano — med-hub, incremento 1 (piloto interno)

VTX-196 · 04/12/2026 · Fonte do critério: [backlog](../../../backlog/projeto.yaml) (VTX-196, auditoria §7 item 5). Base: [PRD](produto/PRD.md), [ADRs](adr/), fluxo [sistema-web-saas](../../../knowledge/processos/fluxos/sistema-web-saas.md) e [política de hospedagem](../../../knowledge/operacao/hospedagem-por-cliente.md).

## 1. Objetivo
Usar o med-hub como **piloto interno** para validar o pipeline de entrega da VTX (bootstrap, CI, harness, evals, e2e), sem tratá-lo como receita. Sucesso = as três histórias abaixo aceitas com CI verde no repositório do produto, dentro do prazo e do teto.

## 2. Recorte (dentro)
| HU | O que entra | Aceite (Gherkin do PRD §5, sem mudar) |
|---|---|---|
| HU-01 | Cadastro, login e recuperação de senha com Supabase Auth ([ADR-002](adr/0002-supabase-nuvem-gratuito.md)) | Cadastro com e-mail confirmado leva ao aceite de termos; link de recuperação válido por 1 hora |
| HU-02 | Perfil (nome, CPF, CRM/UF, especialidade, contato); validação do CPF em `src/dominio/`; atualizar CRM pelo chat com o harness do template, tool crítica com confirmação (human-in-the-loop) e log de auditoria (NFR-07) | "meu CRM é 123456-SP" + confirmação grava CRM e UF e registra no log; CPF com dígito errado é recusado com motivo |
| HU-04 | Aceite de termos de uso, privacidade e contrato, com versão, data e hora; novo aceite quando a versão muda | Chat bloqueado sem aceite; aceite registrado; reaceite na nova versão |

**Indispensável ao pipeline** (e nada além):
- Repositório gerado por `scripts/bootstrap_projeto.sh --tipo web`, com o CI do template (lint, typecheck, test, evals, build, e2e, gitleaks).
- Migrations só das tabelas das três HUs (perfil, aceite de termos, auditoria), com RLS por dono e teste "médico A não lê dados do médico B" (NFR-04 parcial); `SECURITY INVOKER` por padrão e nenhuma função de SQL dinâmico (NFR-05 e NFR-06, lições do [ADR-001](adr/0001-refazer-do-zero.md)).
- Projeto Supabase de **desenvolvimento** no plano Free; nada de produção.
- Testes Vitest dos cenários acima; e2e Playwright da jornada cadastro → aceite → perfil; evals do HU-02 com **modelo falso** (respostas gravadas).

## 3. Fora do incremento 1
- **Incrementos 5 e 6** e o restante do MVP (HU-03 e seguintes) ficam fora até o teto ser revisto com A2. Os incrementos 2, 3, 4 e 7 também não entram agora.
- Modelo de IA real: o HU-02 pelo chat roda com modelo falso. Modelo real depende de custo (A2), do contrato LGPD do provedor (PRD §7) e da VTX-150.
- Dados reais de médicos: o piloto usa só dados **sintéticos** (CPF gerado, CRM fictício). Nenhum usuário externo.
- Texto definitivo dos termos: no incremento 1 os termos são rascunho interno marcado "sem validade jurídica"; o texto real depende do parceiro jurídico.
- Perfis de parceiro e admin, isolamento entre parceiros (HU-22, tarefa seguinte, fora do teto), deploy de produção, domínio e Supabase Pro (A2).
- Homologação hospedada: **Vercel Hobby não** (a política diz que o med-hub é produto em uso). O padrão é Cloudflare Workers + OpenNext numa conta em nome do produto, que ainda não existe. Até lá, a "homologação" do incremento é CI verde + e2e + relatório no PR.

## 4. Prazo
- **Âncora (decisão do agente):** o repo não diz de onde se conta a "semana 10". Usei a âncora mais cedo e conservadora: semana 1 = 23/11 a 29/11/2026, a semana em que a auditoria foi aprovada (24/11/2026).
- **Data-alvo: até a semana 10 (25/01 a 31/01/2027), ou seja, até 31/01/2027.**
- Marcos: semanas 3–4 (até 20/12/2026) VTX-197, com repositório e uma tarefa por HU; semanas 5–8 (até 17/01/2027) HU-01, HU-04 e HU-02, nesta ordem; semanas 9–10 e2e da jornada, relatório de QA e retrospectiva (VTX-205).
- Se atrasar, corta-se escopo (primeiro o HU-02 pelo chat, mantendo o perfil por tela); o teto não aumenta.

## 5. Teto de esforço do Samuel
- **No máximo 1,5 h por semana** no piloto, dentro das 5 h/semana da F14; o trilho de receita vem primeiro ([SCHEMA](../../../backlog/SCHEMA.md)).
- Os agentes decidem o resto e registram; vereditos de PR ficam com o Tzu.
- Uso previsto (estimativa do agente): A2 para criar o repositório (cerca de 15 min, uma vez; dado em 11/12/2026, repositório `SamAlencar/4medco-med-hub`); conta de homologação em nome do produto, se e quando quiser preview (cerca de 30 min, uma vez); leitura do relatório final (cerca de 30 min, semana 10).
- Se uma semana precisar de mais de 1,5 h, o piloto para naquela semana. Subir o teto é A2.

## 6. Publicação (estudo de caso)
Decisão padrão: **não publicar** o med-hub como estudo de caso (site, portfólio, posts) até haver **autorização por escrito** do colega responsável pelo produto. Nenhum agente contata o colega; pedir a autorização é pendência do Samuel. Material de divulgação não cita nome, dados nem resultados do colega.

## 7. Pagamento
**Não há pagamento.** A VTX não fatura o piloto e não há critério de fatura. Só planos gratuitos; qualquer gasto é A2.

## 8. Pendências do Samuel
1. Autorização por escrito do colega para estudo de caso (sem ela, segue "não publicar").
2. ~~A2 para criar o repositório do produto (VTX-197).~~ **Resolvida em 11/12/2026:** o Samuel deu o A2 e o Sys criou o repositório privado [SamAlencar/4medco-med-hub](https://github.com/SamAlencar/4medco-med-hub), ainda vazio (nome no padrão `4medco-*`, que o painel central lê). Registro: [decisões de 11/12/2026](../../../docs/decisoes/2026-12-11-decisoes-samuel.md).
   - 12/12/2026: estrutura inicial feita pelo bootstrap (tipo web), CI verde; tarefas VTX-245 (HU-01), VTX-246 (HU-04) e VTX-247 (HU-02) no [backlog](../../../backlog/projeto.yaml) (VTX-197).
3. Conta de homologação em nome do produto, se quiser preview hospedado.
