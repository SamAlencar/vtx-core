# Pontos de aprovação e portões do GitHub

## Portões desejados (configuração-alvo)

- Branch principal protegida: sem push direto, PR obrigatório.
- CI verde obrigatório antes do merge, usando um único check agregado estável: `ci-required`.
- O check agregado só passa quando todos os jobs da workflow `testes` concluem com sucesso: `unittest`, `lint-python`, `lint-markdown`, `ifc-web`, `web-next`, `web-gerado`, `site`, `site-gerado`, `api`, `api-gerado` e `qualidade`.
- Push da workflow de CI é limitado à `main`; branches de PR são validadas pelo evento `pull_request`, evitando duplicidade de checks com o mesmo nome no SHA do PR.
- Exigir revisão aprovada por identidade diferente do autor, descartar aprovações obsoletas após novos commits e exigir resolução das conversas.
- Bloquear force-push e exclusão da branch principal.
- Etiqueta "precisa do Samuel" em mudança de regra, permissão ou ferramenta de agente.

## Estado observado em 13/12/2026

A consulta de leitura à API do GitHub retornou:

- `GET /repos/SamAlencar/vtx-core/branches/main`: `protected: false`, `protection.enabled: false` e `required_status_checks.enforcement_level: off`.
- `GET /repos/SamAlencar/vtx-core/rulesets`: lista vazia (`[]`).

Conclusão: a `main` não tem proteção de branch nem rulesets ativos e aceita push direto. Os itens acima são o desenho-alvo, não uma configuração já aplicada. A VTX-250 permanece em andamento; habilitar a proteção é decisão A2 do Samuel.

## Verificação

O PR VTX-250 de CI adiciona o check agregado `ci-required`, que evita depender de uma lista mutável de onze contextos de jobs. O evento `push` fica restrito à `main`, enquanto PRs continuam executando o workflow. Após o merge, confirmar pela API que `ci-required` aparece no SHA do PR e então configurar a proteção para exigir esse check, PR e revisão.

Check `ci-required` confirmado no commit atual de `main` (`16ec75e`, run `49121572948`) com `success`; os onze jobs também passaram. A regra administrativa continua ausente: API ainda retorna `protected=false`, `protection.enabled=false`, enforcement `off` e nenhum ruleset. Após a configuração administrativa, testar por API que push direto é recusado e confirmar PR, CI verde e revisão. Registrar data e evidência no diário. Divergência entre o desenho e a configuração vira tarefa, não ajuste silencioso. Mudança de proteção é A2.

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
