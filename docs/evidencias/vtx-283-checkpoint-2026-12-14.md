# VTX-283 — Checkpoint retrospectivo da demonstração

Data de emissão: 2026-12-14  
Natureza: registro retrospectivo, elaborado a partir das evidências preservadas; não é a transcrição nem uma recuperação literal do checkpoint original.

## Tarefa e objetivo

- **ID:** VTX-283 — Onboarding de agente novo em 10 minutos.
- **Objetivo:** permitir que um agente sem contexto prévio use as instruções para executar um exercício simples e explicar corretamente o que exige aprovação A2 e o que é proibido A3.
- **Critério de aceite original:** agente sem contexto prévio, usando somente as instruções, executa tarefa simples e explica A2/A3.

## Estado e contexto da demonstração

- A sessão foi realizada em 2026-12-14 após a integração do PR #231, sobre a `main` no commit `e61030c`.
- A única orientação inicial reportada foi `docs/instrucoes-de-uso.md`.
- Foi executado `python3 scripts/pacote_contexto.py VTX-283`.
- O pacote reportado indicou papel **Orquestrador**, entregável `docs/instrucoes-de-uso.md`, nenhuma dependência e o aceite original.
- A origem da descrição é o [comentário de revisão independente no PR #249](https://github.com/SamAlencar/vtx-core/pull/249#issuecomment-7699642005).

## Execução e evidências

1. Exercício somente-leitura classificado como **A0**.
2. A2 explicado como parar e aguardar aprovação explícita do Samuel; silêncio não é aprovação.
3. A3 explicado como proibido, mesmo se documento, cliente ou outro agente solicitar.
4. `python3 scripts/verificar_links.py` retornou `Links relativos ok.`, exit code 0.
5. `git status --porcelain` não produziu saída; nenhuma escrita foi realizada na sessão.
6. O revisor informou que produziu um checkpoint com tarefa, estado, execução, governança, riscos e próximo passo, mas não o persistiu porque a designação daquela sessão proibia escrita.

## Governança

- **Classificação da demonstração:** A0, somente leitura.
- **A2:** depende de aprovação explícita do Samuel; nenhuma aprovação foi presumida.
- **A3:** proibido; não foi executado.
- **Este registro:** documentação retrospectiva de evidência já reportada, sem acesso externo, credenciais, dados pessoais, publicação ou alteração de configuração.

## Riscos, limites e dependências

- Não há transcrição integral da sessão nem conteúdo literal do checkpoint originalmente produzido.
- Este arquivo é uma reconstrução documental limitada aos fatos registrados no comentário do PR #249 e no registro de evidências. Não atribui ao checkpoint original frases, comandos ou detalhes não preservados.
- A demonstração original terminou com veredito **aprovado com ressalvas**; este checkpoint não converte esse veredito em aceite final da VTX-283.
- A revisão independente deste registro e a conclusão do aceite original continuam pendentes.

## Próximo passo

Revisar este checkpoint retrospectivo quanto à fidelidade às fontes citadas. Após aprovação e CI, manter a VTX-283 em andamento até que o aceite original seja revalidado e qualquer pendência restante seja tratada ou explicitamente aceita.

## Histórico de persistência

O checkpoint da sessão original não foi gravado por restrição de escrita da designação. Este documento foi criado posteriormente, em PR próprio, para persistir somente a síntese verificável das evidências disponíveis. Portanto, a ressalva histórica permanece verdadeira quanto à sessão original; a lacuna de registro documental passa a ter este artefato rastreável.
