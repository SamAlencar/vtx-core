# Evidência — VTX-101: GitHub e GitHub Actions

Data: 2026-12-16

## Achado e correção
A ficha prática ainda descrevia merge após CI verde pelo próprio agente produtor, usando `gh pr merge`. Essa orientação conflita com a governança vigente. O texto foi corrigido para manter auto-merge nativo desabilitado, impedir que o produtor integre o próprio PR e exigir verificador autorizado, CI verde e revisão independente na HEAD exata. A operação com clientes exige identidade distinta, revisão obrigatória e resolução das conversas.

## Escopo
- Atualizada `knowledge/ferramentas/ci-cd/github-actions.md`, incluindo data de revisão e ADR.
- Adicionado teste contratual em `tests/test_guia_github_actions.py` para impedir regressão da regra.
- Mestre e diário registram VTX-101 em andamento até validação da CI e revisão independente.

## Limites
Nenhuma configuração do GitHub, permissão, plano, runner, segredo ou workflow foi alterado. Não houve merge. A execução do gerador oficial do ROADMAP e a validação automatizada ficam para CI/revisor; o ROADMAP não foi editado manualmente.
