# VTX-302 — cobertura contínua somente-leitura (2026-12-16)

Rodada somente-leitura pela API do GitHub (helper `custom.github-vtx`,
comando `surface-audit` e leituras associadas), em 2026-12-16, sobre a
`main` do `vtx-core` em `463c0474acbea2cd7143ab109c2564e5ff1cfca7`
(49 pendentes). Nenhuma visibilidade, permissão, publicação, workflow
externo ou artefato foi alterado. Valores de segredo nunca foram
impressos nem gravados: alertas e inspeção de conteúdo registraram
apenas contagens, tipos e localização.

Esta rodada entrega o mecanismo de **cobertura contínua** que faltava à
parcial anterior: `scripts/auditar_superficies_publicas.py` (somente
leitura, sem dependência nova) mais o workflow agendado diário
`.github/workflows/vtx-302-auditar-superficies.yml`, com permissões
apenas de leitura (`contents`, `actions`, `security-events`), sem
segredo configurado e sem disparo manual. Achado confirmado (alerta de
secret scanning aberto ou padrão de token/chave/CPF na amostra de
artefatos/logs) reprova o run; lacuna conhecida vira linha nomeada no
relatório, nunca ausência alegada. Complementa a
[revalidação de superfícies](vtx-302-revalidacao-superficies-2026-12-16.md),
a [cobertura de logs e artefatos](vtx-302-cobertura-logs-artefatos-2026-12-16.md)
e o [relatório de exposição pública](../auditorias/exposicao-publica-classificacao.md).

## 1. Superfícies por repositório (API, 2026-12-16)

| Repositório | Visibilidade | Branch padrão | Branches | Workflows registrados | Releases | Artefatos | Runs (total) | Pages |
|---|---|---|---:|---:|---:|---:|---:|---|
| `SamAlencar/vtx-core` | public | `main` protegida | 552 | 10 | 0 | 617 SBOM (13.048.983 bytes, 0 expirados) | 3.881 | não |
| `SamAlencar/painel-central` | public | `main` não protegida | 2 | 3 | 0 | 1 `github-pages` (19.938 bytes) | 183 | sim, workflow |
| `SamAlencar/vtx-acompanhamento` | public | `main` não protegida | 8 | 1 | 0 | 0 | 27 | não |
| `SamAlencar/plataforma-projetos` | public | `master` não protegida | 3 | 2 | 0 | 0 | 4 | não |

No `vtx-core`, só 3 dos 10 workflows registrados têm arquivo na `main`
(`testes`, `supply-chain`, `vtx-249-verificar-painel`); os demais são
registros temporários de rodadas anteriores e o dinâmico do Dependabot.
Nenhum foi removido ou desativado nesta tarefa.

## 2. Secret scanning e varreduras (somente leitura)

| Repositório | Secret scanning | Push protection | Alertas abertos | Gitleaks na branch padrão |
|---|---|---|---|---|
| `vtx-core` | **disabled** (API 404) | disabled | não consultável | sim, `testes.yml` (job `qualidade`) |
| `painel-central` | enabled | enabled | **0** (API 200) | não |
| `vtx-acompanhamento` | **disabled** (API 404) | disabled | não consultável | não (`docs.yml` sem Gitleaks) |
| `plataforma-projetos` | **disabled** (API 404) | disabled | não consultável | não na `master` (`gitleaks.yml` registrado, arquivo ausente, HTTP 404) |

Code scanning sem análise nos quatro (API 404) e Dependabot alerts
desabilitados nos quatro (API 403), como na rodada anterior. Habilitar
secret scanning, push protection, alertas ou proteção de branch é
mudança administrativa: **A2 de Samuel**, não executada.

## 3. Inspeção de conteúdo de artefatos (amostra ampliada)

Quatro artefatos baixados e escaneados localmente só por contagem de
padrões, com o mesmo `contar_padroes` do script entregue:

| Artefato | Run | Entradas | Token/chave/CPF/bearer | E-mails |
|---|---|---|---:|---:|
| `vtx-core` `16995467681` (SBOM mais recente, 20.123 bytes) | `49790362048` | `bom.cdx.json` | 0 | 2 |
| `vtx-core` `16960851168` (SBOM intermediário, 21.167 bytes) | `49712567399` | `bom.cdx.json` | 0 | 2 |
| `vtx-core` `16943639221` (SBOM mais antigo listado, 21.167 bytes) | `49679935946` | `bom.cdx.json` | 0 | 2 |
| `painel-central` `16967980000` (`github-pages`, 19.938 bytes) | `49729066484` | `artifact.tar` com 7 entradas | 0 | 0 |

Amostra acumulada das rodadas: 4 de 618 artefatos listados. Os SBOMs
têm nome, tamanho e origem homogêneos (mesmo workflow), mas o conteúdo
dos demais não foi inspecionado; ausência absoluta não é afirmada. Os
2 e-mails por SBOM são compatíveis com metadados públicos de
mantenedores de pacotes, sem reproduzir valores.

## 4. Inspeção de logs (amostra ampliada)

Cauda de até 400 linhas por job (o log do `vtx-core` retornou 1.003
linhas e foi escaneado inteiro), só contagens:

| Job | Run | Linhas | Token/chave/CPF/bearer | Atribuições mascaradas | Não mascaradas | E-mails |
|---|---|---:|---:|---:|---:|---:|
| `vtx-core` qualidade (job `153396065072`) | `49790362121` | 1.003 | 0 | 3 | 0 | 0 |
| `painel-central` gerar (job `153190545864`) | `49729066484` | 366 | 0 | 3 | 0 | 1 |
| `vtx-acompanhamento` preview-and-generator-tests (job `153277719218`) | `49755662440` | 360 | 0 | 4 | 0 | 0 |
| `plataforma-projetos` validar-manifesto-conexoes (job `152097470819`) | `49414248646` | 212 | 0 | 2 | 0 | 0 |

Amostra acumulada: 8 logs de 4.095 runs somados nos quatro
repositórios. Logs históricos completos não foram varridos; ausência
absoluta não é afirmada.

## 5. Cobertura contínua entregue e seus limites

- `scripts/auditar_superficies_publicas.py`: inventaria os quatro
  repositórios (visibilidade, proteção da branch padrão, workflows,
  releases, artefatos, runs, Pages, alertas redigidos) e amostra
  artefatos/logs com contagem de padrões. Token opcional de
  `GH_TOKEN`/`GITHUB_TOKEN`, nunca impresso; endpoint inacessível vira
  lacuna nomeada. Testes em
  `tests/test_auditar_superficies_publicas.py` provam que o valor de um
  alerta nunca sai do auditor e que o workflow é somente-leitura.
- `.github/workflows/vtx-302-auditar-superficies.yml`: agendamento
  diário (06:23 UTC), permissões só de leitura, sem segredo
  configurado. O token do job alcança o `vtx-core`; nos outros
  repositórios públicos, endpoints que exigem permissão neles
  (artefatos, logs, alertas) aparecem como lacunas nomeadas no run.
  Cobertura plena dos outros três pelo agendamento exigiria token de
  leitura próprio: decisão e segredo de Samuel (A2), não criado aqui.
- A coleta desta evidência usou o helper da coordenação, cujo token
  alcança os quatro repositórios para leitura; é essa leitura que
  sustenta as tabelas acima.

## 6. Estado da VTX-302

Achados B-01 a B-09 seguem válidos e sem saneamento executado. A
VTX-302 permanece **parcial nomeada**: (a) habilitar secret
scanning/push protection e proteção de branch nos repositórios sem
cobertura depende de A2 de Samuel; (b) a cobertura contínua entregue
amostra artefatos/logs e, pelo token do job, tem lacunas nomeadas nos
outros repositórios — varredura exaustiva dos 4.095 runs e dos 618
artefatos não foi executada nem é alegada, e a conclusão de ausência
absoluta continua exigindo o item (a) ou token de leitura A2. Sem A2,
custo, segredo, dado pessoal ou publicação nesta rodada.
