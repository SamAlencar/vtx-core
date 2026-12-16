# VTX-259 — fechamento: atualização automática de dependências

Data: 15/12/2026

## Aceite

PRs semanais agrupados por ecossistema, CI verde exigido e nada mescla sem veredito.

## Evidência de configuração

`.github/dependabot.yml` declara três ecossistemas (`uv`, `npm` e
`github-actions`), todos com `schedule.interval: weekly` e limite de 5 PRs
abertos. Os agrupamentos separam `major` de `minor`/`patch` em `uv` e
`github-actions`; em `npm` só há grupo `minor`/`patch`, para salto maior abrir
PR individual por dependência e fechar com CI verde na própria HEAD.

## Evidência funcional da execução

O Dependabot está executando de fato, não só configurado. PRs abertos por ele
na data desta evidência:

- #278: grupo `python-minor-patch` do ecossistema `uv` (coverage 7.10.6 →
  7.18.0), aberto e não mesclado.
- #225, #226, #228, #229 e #230: saltos maiores de npm em PRs individuais
  (eslint e eslint-config-next 9/15 → 10/16, next 15 → 16), abertos e não
  mesclados, aguardando migração combinada por template com CI verde.

Nenhum deles foi mesclado automaticamente: o gate de CI verde e veredito na
HEAD exata continua valendo para PR de dependência como para qualquer PR.

## Evidência automatizada

`tests/test_dependabot.py` cobre: ecossistemas semanais com limite de PRs,
diretórios npm exatos/únicos/existentes, escopo de diretório por ecossistema,
agrupamentos separando major de minor/patch, auditoria npm de todos os
lockfiles, GitHub Actions fixadas por SHA, CI executando em PR com gate
`ci-required` agregando os jobs e a política de CI + aprovação + merge pelo
verificador.

## Limites

Nenhuma alteração de configuração do Dependabot, proteção de branch ou
permissões. Saltos maiores abertos seguem como trabalho de migração próprio,
um por PR e só com CI verde; não fazem parte deste aceite. Sem A2, custo,
publicação, segredo ou dado pessoal.
