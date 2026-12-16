# Evidência — VTX-101: GitHub e GitHub Actions

Data: 2026-12-16

## Aceite e estado anterior

O entregável do mestre é `knowledge/ferramentas/ci-cd/github-actions.md`
(uso prático; teoria de Git e CI/CD na VTX-019), com dependência
VTX-098 concluída. A ficha no modelo de 10 seções foi concluída no
diário de 2026-10-28 e já estava fora do ROADMAP gerado, mas o mestre
seguia defasado em `a fazer`.

## Achado e correção

A ficha ainda descrevia merge após CI verde pelo próprio agente
produtor, usando `gh pr merge`. Essa orientação conflita com a
governança vigente. O texto foi corrigido para manter auto-merge
nativo desabilitado, impedir que o produtor integre o próprio PR e
exigir verificador autorizado, CI verde e revisão independente na
HEAD exata. A operação com clientes exige identidade distinta,
revisão obrigatória e resolução das conversas.

## Pacote

- `knowledge/ferramentas/ci-cd/github-actions.md` atualizada
  (governança, checklist, ADR e data de revisão 2026-12-16).
- `tests/test_guia_github_actions.py`: teste de contrato que impede
  a regressão da regra de integração.
- `knowledge/INDEX.md` com a data de revisão atualizada; registro no
  `catalogo.yaml` já existente (curadoria segue na fila da VTX-300).
- Mestre e diário de 2026-12-16 registram VTX-101 `concluído` (uma
  entrada), reconciliando o mestre sem mudar o status efetivo.
- ROADMAP regenerado somente pelo gerador oficial
  `scripts/gerar_roadmap.py` a partir dos arquivos do backlog
  obtidos pela API: 73 tarefas pendentes, VTX-101 fora.

## Limites

Nenhuma configuração do GitHub, permissão, plano, runner, segredo ou
workflow foi alterado. Sem A2 novo, custo, conta, segredo, dado
pessoal ou publicação. A ficha descreve o uso prático e a política;
a configuração real de proteção de branch é da VTX-064/VTX-250 e a
teoria de Git e CI/CD é da VTX-019.
