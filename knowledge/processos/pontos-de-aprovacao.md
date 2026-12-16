# Pontos de aprovação e portões do GitHub

## Portões desejados (configuração-alvo)

- Branch principal protegida: sem push direto, PR obrigatório.
- CI verde obrigatório antes do merge, usando um único check agregado estável: `ci-required`.
- O check agregado só passa quando todos os jobs da workflow `testes` concluem com sucesso: `unittest`, `lint-python`, `lint-markdown`, `ifc-web`, `web-next`, `web-gerado`, `site`, `site-gerado`, `api`, `api-gerado` e `qualidade`.
- Push da workflow de CI é limitado à `main`; branches de PR são validadas pelo evento `pull_request`, evitando duplicidade de checks com o mesmo nome no SHA do PR.
- Exigir ao menos uma revisão aprovada por identidade diferente do autor, descartar aprovações obsoletas após novos commits e exigir resolução das conversas.
- Bloquear force-push e exclusão da branch principal.
- Etiqueta "precisa do Samuel" em mudança de regra, permissão ou ferramenta de agente.

## Estado observado em 15/12/2026

Consultas de leitura à API do GitHub:

- `GET /repos/SamAlencar/vtx-core/branches/main`: `protected: true`; a branch está sob proteção.
- `GET /repos/SamAlencar/vtx-core/rulesets/29515867`: ruleset `Proteção da main`, `enforcement: active`, aplicado a `refs/heads/main`.
- Regras ativas: bloqueio de exclusão, bloqueio de non-fast-forward, PR obrigatório e checks obrigatórios `unittest`, `lint-python`, `qualidade` e `ci-required`.
- Lacunas ainda verificadas no ruleset: `required_approving_review_count: 0`, `dismiss_stale_reviews_on_push: false` e `required_review_thread_resolution: false`.

Conclusão: a proteção administrativa da `main` está ativa, mas o portão de revisão independente ainda não está completo no ruleset. Não afirmar que há exigência administrativa de aprovação, descarte de aprovação obsoleta ou resolução de conversas enquanto esses campos não forem configurados e consultados novamente. Também não há evidência registrada de teste controlado que demonstre a recusa de push direto. A VTX-250 permanece em andamento para fechar essas lacunas. Qualquer alteração de proteção continua sujeita à aprovação A2 aplicável; este documento não autoriza mudança administrativa.

## Verificação

Após cada alteração de proteção:

1. Consultar `GET /repos/SamAlencar/vtx-core/branches/main` e o ruleset aplicado à `refs/heads/main`.
2. Confirmar que o enforcement está ativo e que PR obrigatório, checks, quantidade mínima de aprovações, descarte de aprovações obsoletas e resolução de conversas correspondem à política aprovada.
3. Confirmar checks verdes na HEAD exata do PR.
4. Executar teste controlado e autorizado de tentativa de push direto, sem contornar a proteção nem alterar a `main`; registrar o resultado observável. Se o teste não puder ser feito com segurança, registrar a limitação, sem declarar o comportamento comprovado.
5. Registrar data, endpoint, identificador do ruleset e resultado no diário. Divergência entre desenho e configuração vira tarefa, não ajuste silencioso.

O check agregado `ci-required` evita depender de uma lista mutável de contextos de jobs. O evento `push` da workflow de CI fica restrito à `main`, enquanto PRs continuam executando pelo evento `pull_request`. A confirmação do check em um SHA não comprova, por si só, que as regras administrativas estejam exigindo revisão.

## Marcos de aprovação: PR, release e produção

| Marco | Condição verificável | Autoridade / evidência |
|---|---|---|
| Abrir PR | Escopo, risco, critérios de aceite e testes descritos; nenhuma credencial ou dado pessoal no diff | Produtor registra no PR |
| Integrar na `main` | CI verde e revisão independente aprovada na HEAD exata; conversas tratadas | Verificador autorizado registra o veredito e executa o merge; produtor não mescla o próprio PR |
| Preparar release | Versão/artefato identificável, notas de mudança, checklist e plano de rollback; validação em preview/staging quando aplicável | Responsável técnico registra evidências; isso não autoriza publicação |
| Publicar em produção | Aprovação explícita do Samuel antes de deploy, domínio/DNS, loja ou outra publicação externa | A2 individual do Samuel, registrada conforme a governança; silêncio não aprova |
| Encerrar release | Smoke test pós-publicação, monitoramento inicial e rollback disponível; incidentes seguem o runbook | Responsável operacional registra resultado e escala desvios |

**Fronteira importante:** merge na `main` não é release nem autorização para produção. Revisão técnica, check verde, etiqueta ou aval delegado para merge não substituem a aprovação A2 do Samuel para publicar. Esta regra vale também quando a hospedagem oferece deploy automático após merge: o gatilho técnico deve permanecer desativado até a aprovação aplicável.

## Referências normativas

- [Governança e aprovações](governanca-e-aprovacoes.md): classificação A0–A3 e ações A2.
- [Porta para produção](porta-para-producao.md): CI, revisão cruzada e classe de risco.
- [Runbook de incidentes](../operacao/incidentes.md): contenção, recuperação e encerramento.
