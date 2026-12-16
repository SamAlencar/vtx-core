# VTX-302 — cobertura de logs, artefatos e secret scanning (2026-12-16)

Coleta somente-leitura pela API do GitHub (helper `custom.github-vtx`,
comando `surface-audit` e leituras associadas), em 2026-12-16, sobre a
`main` do `vtx-core` em `4a5028b0cfd06f8c090277195ee2f47c7ae99062`.
Nenhuma visibilidade, permissão, publicação, workflow ou artefato foi
alterado. Valores de segredo nunca foram impressos nem gravados: a
inspeção de logs e artefatos registrou apenas contagens de padrões.

Esta rodada fecha a pendência nomeada da parcial anterior — cobertura e
inspeção de logs e conteúdo de artefatos e secret scanning nos demais
repositórios — incluindo `SamAlencar/plataforma-projetos`, que ainda não
constava do inventário. Complementa
[revalidação de superfícies](vtx-302-revalidacao-superficies-2026-12-16.md)
e o [relatório de exposição pública](../auditorias/exposicao-publica-classificacao.md).

## 1. Superfícies por repositório (API, 2026-12-16)

| Repositório | Visibilidade | Branch padrão protegida | Branches | Workflows ativos | Releases | Artefatos | Runs (total) | Pages |
|---|---|---|---:|---:|---:|---:|---:|---|
| `SamAlencar/vtx-core` | public | `main` protegida | 543 | 10 | 0 | 544 SBOM (11.514.848 bytes, 0 expirados) | 3.732 | não |
| `SamAlencar/painel-central` | public | `main` não protegida | 2 | 3 | 0 | 2 `github-pages` (39.838 bytes) | 183 | sim, workflow |
| `SamAlencar/vtx-acompanhamento` | public | `main` não protegida | 6 | 1 | 0 | 0 | 22 | não |
| `SamAlencar/plataforma-projetos` | public | `master` não protegida | 3 | 2 registrados | 0 | 0 | 4 | não |

Classificação: `vtx-core`, `vtx-acompanhamento` e `plataforma-projetos`
são **internos expostos** (backlog, PRD, visão de produto e documentos de
idealização em repositórios públicos); `painel-central` é **público por
desenho**, com o payload operacional já registrado no achado B-02.
`plataforma-projetos` tem 8 arquivos na `master` (`README.md`,
`conexoes.yaml`, `docs/` com visão/briefing/entrevista/Tekto e testes) e
nenhuma integração ou credencial ativada, segundo o próprio README.

## 2. Secret scanning e varreduras (somente leitura)

| Repositório | Secret scanning (GitHub) | Push protection | Alertas abertos | Gitleaks em workflow na branch padrão |
|---|---|---|---|---|
| `vtx-core` | **disabled** (API 404 "Secret scanning is disabled") | disabled | não consultável | sim, em `testes.yml` (job `qualidade`) |
| `painel-central` | enabled | enabled | **0** (API 200) | não |
| `vtx-acompanhamento` | **disabled** (API 404) | disabled | não consultável | não (`docs.yml` sem Gitleaks) |
| `plataforma-projetos` | **disabled** (API 404) | disabled | não consultável | não na `master`: workflow `gitleaks` consta registrado na API, mas `.github/workflows/gitleaks.yml` não existe na árvore da `master`; a única execução localizada (run `49131121314`, job "Varredura de segredos") terminou em **failure** e o log já não está disponível (404 no blob) |

Code scanning: sem análise nos quatro repositórios (API 404 "no analysis
found"). Dependabot alerts: desabilitados nos quatro (API 403).
Habilitar secret scanning, push protection ou alertas é mudança
administrativa: **A2 de Samuel**, não executada nesta tarefa.

## 3. Inspeção de conteúdo de artefatos (amostra nomeada)

- `vtx-core`, artefato `16976075656`
  (`sbom-cyclonedx-b813638843490f18509e3cd590e791ba11f20201`, 21.167
  bytes, run `49749017706`): ZIP com 1 arquivo, `bom.cdx.json`
  (246.217 bytes, 1.102 componentes). Padrões: 0 token GitHub, 0 chave
  AWS, 0 chave privada, 0 bearer, 0 CPF, 0 atribuição de senha/token;
  2.204 e-mails, compatíveis com metadados públicos de mantenedores de
  pacotes no SBOM — classificados como públicos por origem, sem
  reproduzir valores.
- `painel-central`, artefato `16967980000` (`github-pages`, 19.938
  bytes, run `49729066484`, expira 2026-12-17): ZIP com `artifact.tar`
  (7 entradas: `index.html`, assets JS/CSS, favicon). Padrões: 0 em
  todas as categorias acima, inclusive e-mail e CPF.
- `vtx-acompanhamento` e `plataforma-projetos`: 0 artefatos listados;
  nada a inspecionar.

Amostra: 2 de 546 artefatos. Os 544 SBOMs têm nome, tamanho e origem
homogêneos (mesmo workflow), mas conteúdo dos demais não foi inspecionado;
não se afirma ausência absoluta.

## 4. Inspeção de logs (amostra nomeada)

Cauda de até 400 linhas por job, escaneada localmente por padrões, sem
imprimir linhas nem valores:

| Job | Run | Linhas | Token/chave privada/CPF | Atribuições secret/token | E-mails |
|---|---|---:|---|---|---|
| `vtx-core` SBOM/OSV (job `153258123548`) | `49749807382` | 271 | 0 | 1, valor mascarado (`***`) | 0 |
| `painel-central` gerar (job `153190545864`) | `49729066484` | 366 | 0 | 5 (4 mascaradas, 1 palavra curta) | 2 (1 `users.noreply.github.com`, 1 falso positivo de versão) |
| `vtx-acompanhamento` tests (job `152201903535`) | `49444462375` | 355 | 0 | 4, todas mascaradas | 0 |
| `plataforma-projetos` validar-manifesto (job `152097470819`) | `49414248646` | 212 | 0 | 2, todas mascaradas | 0 |
| `plataforma-projetos` gitleaks (job `151184836289`) | `49131121314` | log indisponível (404) | — | — | — |

Amostra: 4 logs de 3.941 runs somados nos quatro repositórios. Logs
históricos completos não foram varridos; ausência absoluta não é afirmada.

## 5. Achados novos e encaminhamento

1. **B-07 — alto: secret scanning do GitHub desabilitado em 3 dos 4
   repositórios públicos** (`vtx-core`, `vtx-acompanhamento`,
   `plataforma-projetos`), sem push protection; só o `painel-central`
   tem secret scanning ativo, com 0 alertas abertos. No `vtx-core` há
   Gitleaks no CI como compensação parcial; nos outros dois, nenhuma
   cobertura demonstrada. Encaminhamento: decisão A2 de Samuel para
   habilitar secret scanning/push protection por repositório (mudança
   administrativa, fora desta tarefa).
2. **B-08 — médio: cobertura gitleaks da `plataforma-projetos` não está
   na branch padrão.** O workflow consta registrado, mas o arquivo não
   existe na `master`, a única execução localizada falhou e o log
   expirou. Encaminhamento: dono `agente-qualidade-seguranca` propor, em
   tarefa própria naquele repositório, workflow de varredura na `master`
   com evidência verde por SHA; nenhuma alteração feita aqui.
3. **B-09 — médio: branches padrão sem proteção fora do `vtx-core`.**
   `painel-central`, `vtx-acompanhamento` e `plataforma-projetos`
   retornam `protected=false`. Encaminhamento: A2 de Samuel para
   qualquer mudança de proteção/permissão; registrado apenas como risco.

Os achados B-01 a B-06 da rodada anterior seguem válidos e sem
saneamento executado (visibilidade e publicação continuam A2).

## 6. Estado da VTX-302

Inventário agora cobre os quatro repositórios referenciados, com
classificação, risco e encaminhamento por superfície, e a inspeção de
logs/artefatos e secret scanning foi executada por amostragem nomeada e
leitura de API. A VTX-302 permanece **parcial nomeada**: (a) habilitar
secret scanning/push protection e proteção de branch depende de A2 de
Samuel; (b) varredura exaustiva dos 3.941 runs e dos 546 artefatos não
foi executada nem é alegada — a conclusão de ausência absoluta exigiria
cobertura automatizada contínua, que é justamente o item (a). Sem A2,
custo, segredo, dado pessoal ou publicação nesta rodada.
