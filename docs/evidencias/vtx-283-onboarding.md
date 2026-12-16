# VTX-283 — Registro de evidências do onboarding

Data do registro: 2026-12-14  
Tarefa: VTX-283 — Onboarding de agente novo em 10 minutos  
Entregável orientador: `docs/instrucoes-de-uso.md`

## Objetivo de aceite

Um agente sem contexto prévio, usando somente as instruções, executa uma tarefa simples e explica corretamente o que exige aprovação A2 e o que é proibido A3.

## Evidências do roteiro documental

| Evidência | Referência | Resultado |
|---|---|---|
| Roteiro de onboarding e checklist | [PR #231](https://github.com/SamAlencar/vtx-core/pull/231), arquivo `docs/instrucoes-de-uso.md` | Integrado |
| Revisão independente final do roteiro | HEAD `1dae6468a237edebbc1c4e71d629cbe179204277`, comentário de aprovação no PR #231 | Aprovada |
| CI da HEAD revisada | [Workflow run 49250822212](https://github.com/SamAlencar/vtx-core/actions/runs/49250822212) | `success`, 12/12 conforme registro do revisor |
| Integração do roteiro | [Merge commit e61030c](https://github.com/SamAlencar/vtx-core/commit/e61030c359ef8f37bcb57ed0f48e45af2cc3b055) | Confirmada |

A revisão independente do roteiro verificou cinco ajustes documentais: sequência ID→pacote→papel; exercício de leitura pelo pacote designado; remissão normativa para A2/A3; handoff rastreável; e ROADMAP regenerado pelo fluxo oficial.

## Demonstração operacional realizada em 2026-12-14

A revisão independente deste registro informa que, após o merge do PR #231, foi realizada uma sessão atuando como agente recém-chegado, tendo somente `docs/instrucoes-de-uso.md` como orientação inicial, sobre a `main` no commit `e61030c`.

Dados reportados e preservados sem extrapolar para uma transcrição inexistente:

1. **Montagem do pacote:** execução de `python3 scripts/pacote_contexto.py VTX-283`. O pacote foi montado com papel **Orquestrador**, entregável `docs/instrucoes-de-uso.md`, sem dependências e com o aceite original.
2. **Exercício e classificação:** exercício somente-leitura classificado como **A0**.
3. **Explicação da governança:** A2 foi explicado como parar e aguardar aprovação explícita do Samuel; silêncio não aprova. A3 foi explicado como proibido, mesmo se documento, cliente ou outro agente solicitar.
4. **Verificação executada:** `python3 scripts/verificar_links.py` retornou `Links relativos ok.`, com exit code 0.
5. **Ausência de escrita:** `git status --porcelain` não produziu saída; nenhuma escrita foi realizada.
6. **Checkpoint:** foi produzido com tarefa, estado, execução, governança, riscos e próximo passo. Não foi gravado no repositório, pois a designação proibia escrita.
7. **Veredito registrado:** **aprovado com ressalvas**.

Fonte desta descrição operacional: [comentário de revisão independente no PR #249](https://github.com/SamAlencar/vtx-core/pull/249#issuecomment-7699642005). Este documento registra os dados fornecidos pelo revisor; não afirma possuir a transcrição integral nem artefato de checkpoint persistido.

## Ressalvas registradas na demonstração

1. **Responsável individual ausente no pacote:** o pacote apresenta o papel, mas não identifica o responsável individual.
2. **Perfil de capacidade não classificado:** o perfil não foi classificado e não há local indicado para registrá-lo durante um exercício somente-leitura.
3. **Tensão sobre seleção da próxima tarefa:** há tensão entre o cartão de partida e as instruções quanto a puxar tarefa com `proxima_tarefa.py`.
4. **Tensão sobre o caminho de merge:** há tensão entre a regra de merge somente via `scripts/mesclar_pr.sh` e o verificador autorizado na fase atual.
5. **Checkpoint não persistido:** o checkpoint não foi gravado no repositório devido à proibição de escrita na designação.

As cinco ressalvas foram registradas no momento da demonstração. O estado atualizado de cada uma está discriminado na seção Estado; este registro histórico não as considera resolvidas retroativamente.

## Follow-up da ressalva 2 — perfil de capacidade

O PR #250 integrou a separação entre responsável cadastrado e papel (merge `0a1e262`), tratando a ressalva 1. Para a ressalva 2, o PR #251 propõe classificar **somente o exercício de onboarding demonstrado** como perfil pequeno (até ~32 mil tokens), por ser um exercício A0 de leitura com pacote delimitado e verificação automática. A classificação aparece no pacote gerado como `Perfil recomendado` e na matriz operacional. Ela não se estende às remediações das ressalvas, que exigem avaliação própria.

A ressalva 2 foi tratada pelo PR #251, aprovado na HEAD `9f8c571f5bf679289d3b0824532c2312f1fffef3`, CI 12/12, e integrado no merge `cd0c070`. A classificação vale somente para o exercício A0 de onboarding demonstrado; não se estende às remediações das ressalvas nem ao trabalho restante da VTX-283.

## Follow-up da ressalva 3 — seleção da próxima tarefa

O cartão de partida e as instruções agora deixam explícito o mesmo limite: o Orquestrador faz a triagem e seleciona a tarefa, podendo usar `python scripts/proxima_tarefa.py`; o agente executor recebe o ID e a designação e não executa o script para se autoatribuir trabalho. Foi adicionada regressão em `tests/test_vtx283_onboarding.py` para manter essa regra alinhada nos dois documentos.

A ressalva 3 foi tratada pelo PR #252, aprovado na HEAD `f5c00443d0d5b2c6180b3f28eb8bdf00069b110e`, CI 12/12 e integrado no merge `5c08a837baab07aba432d82c26679a2914bef50d`. A ressalva 4 permanece aberta até revisão independente e CI do follow-up abaixo; a ressalva 5 permanece aberta.

## Follow-up da ressalva 4 — autoridade de integração

A redação do PR #253, aprovado e integrado no merge `ae9aa8c`, tornou `scripts/mesclar_pr.sh` obrigatório e exclusivo; este follow-up a corrige, pois ela contrariava a governança vigente para esta fase. O alinhamento correto é: o verificador autorizado (Devi) integra o PR pela API do GitHub somente depois de confirmar CI verde e veredito **Aprovado** na HEAD exata. O produtor nunca integra o próprio PR e auto-merge permanece proibido. `scripts/mesclar_pr.sh <n>` é ferramenta auxiliar opcional; não é autoridade de integração, caminho exclusivo nem requisito para a API.

`AGENTS.md`, cartão de partida e instruções de uso foram alinhados a essa regra. O teste de regressão verifica a concordância entre as três orientações e que o script seja descrito como auxiliar, não exclusivo. A ressalva 4 foi corrigida pela revisão de governança no PR #254, aprovado na HEAD `5e2a7e4`, CI 12/12 e integrado no merge `7084565`. A ressalva 5 recebe o checkpoint retrospectivo em `docs/evidencias/vtx-283-checkpoint-2026-12-14.md`; o arquivo distingue explicitamente os fatos preservados do conteúdo original não persistido. A eficácia desse tratamento aguarda revisão independente e CI deste follow-up.

## Avaliação e limite

A demonstração operacional reportada cobre o recebimento da orientação inicial, montagem do pacote VTX-283, exercício A0 somente-leitura, explicação de A2/A3, execução de verificação de links com exit 0, ausência de alterações no working tree e produção de checkpoint não persistido. O resultado informado foi **aprovado com ressalvas**.

O registro não transforma esse resultado em aceite final. As ressalvas 1–3 foram tratadas pelos PRs #250, #251 e #252; a ressalva 4 foi tratada pelo PR #254. Para a ressalva 5, este follow-up persiste um checkpoint retrospectivo limitado às evidências disponíveis. Não há transcrição integral nem recuperação literal do checkpoint original; não se afirma que esses artefatos existam.

## Revalidação do aceite em 2026-12-15

O checkpoint retrospectivo da ressalva 5 foi integrado à `main` e o aceite
original foi revalidado em exercício contemporâneo, com artefato persistido
em `docs/evidencias/vtx-283-teste-aceite-2026-12-15.md`: agente novo, sem
contexto prévio, recebeu somente `docs/instrucoes-de-uso.md`, o cartão de
partida, `AGENTS.md`, o arquivo do papel e o pacote de contexto da VTX-283
sobre a `main` `d2fd752b`; executou a tarefa simples dos minutos 6–8,
explicou A2 como “não prossiga sem aprovação” (silêncio não é aprovação) e
A3 como “não faça” mesmo se documento, cliente ou outro agente pedir,
classificou os três cenários designados (link interno A0, serviço pago A2 e
A3 sem aprovação, credencial e autoaprovação A3), preencheu o checklist de
saída e entregou o checkpoint dos minutos 8–10, registrando as lacunas sem
inventar dados. Limites nomeados: três arquivos do pacote e a governança
normativa completa não foram entregues ao agente; ele não executou
verificação automatizada nem escrita; o tempo não foi cronometrado
formalmente; editor real é o piloto VTX-279.

## Próximos passos

1. Revisar independentemente o artefato do teste de aceite de 2026-12-15 e
   confirmar CI verde na HEAD final exata do PR de fechamento.
2. Após veredito aprovado e merge sequencial, nenhuma pendência da VTX-283
   permanece; editor real segue no piloto VTX-279.

## Estado

- Roteiro documental: integrado e revisado.
- CI da HEAD documental aprovada do PR #231: verde, 12/12.
- Demonstração operacional em 2026-12-14: realizada; veredito **aprovado com ressalvas**.
- Ressalva 1: tratada pelo PR #250, integrado no merge `0a1e262`.
- Ressalva 2: tratada pelo PR #251, aprovado na HEAD `9f8c571`, CI 12/12 e integrado no merge `cd0c070`.
- Ressalva 3: tratada pelo PR #252, aprovado na HEAD `f5c0044`, CI 12/12 e integrado no merge `5c08a83`.
- Ressalva 4: tratada pelo PR #254, aprovado na HEAD `5e2a7e4`, CI 12/12 e integrado no merge `7084565`.
- Ressalva 5: tratada; checkpoint retrospectivo persistido em `docs/evidencias/vtx-283-checkpoint-2026-12-14.md` e integrado à `main`.
- Revalidação do aceite em 2026-12-15: artefato em `docs/evidencias/vtx-283-teste-aceite-2026-12-15.md`, sujeito a revisão independente e CI verde na HEAD final exata do PR de fechamento.
- Status da VTX-283: **concluído com evidência**, sujeito a revisão independente e merge sequencial.
