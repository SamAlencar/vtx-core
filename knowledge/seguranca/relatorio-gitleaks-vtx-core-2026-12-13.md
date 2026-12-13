# Relatório de varredura Gitleaks — vtx-core

- Data da execução: 2026-12-13
- Ferramenta: Gitleaks 8.30.1
- Workflow: `.github/workflows/testes.yml`, job `qualidade`
- Execução: [GitHub Actions #49115919251](https://github.com/SamAlencar/vtx-core/actions/runs/49115919251)
- Evento: `pull_request`
- HEAD examinado: `6f1d3c65aff725489c240310fcd1ac1b756586e6`
- Checkout: `fetch-depth: 0`
- Comando: `gitleaks detect --no-banner --redact` (sem `--log-opts`)
- Resultado: **nenhum vazamento detectado**
- Cobertura reportada pelo Gitleaks: 572 commits, aproximadamente 7,72 MB de conteúdo Git.

## Interpretação

A execução examinou o histórico Git completo disponível no checkout daquele HEAD, e não apenas o diff do pull request. O job e os demais portões de CI concluíram com sucesso. O resultado é uma evidência pontual do estado examinado; não prova ausência de segredos em arquivos não versionados, em outros repositórios, em sistemas externos ou em commits posteriores.

O workflow atual repete a varredura no CI para os eventos configurados em `.github/workflows/testes.yml`. Se um segredo real for encontrado em execução futura, não registrar seu valor no relatório, issue ou comentário; tratar a rotação e a revogação como ação sensível A2.

## Limite de escopo desta rodada

Este relatório cobre exclusivamente o repositório `SamAlencar/vtx-core`. Os projetos-piloto foram deliberadamente excluídos da execução atual; nenhum resultado sobre eles é afirmado aqui.
