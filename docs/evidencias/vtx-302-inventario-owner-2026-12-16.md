# VTX-302 — inventário completo do owner e cobertura dos nove repositórios (2026-12-16)

Rodada somente-leitura pela API do GitHub (helper `custom.github-vtx`,
comandos `list-user-repos` e `surface-audit`, estendidos nesta rodada
sem imprimir valor de segredo), em 2026-12-16, sobre a `main` do
`vtx-core` em `645423cccf50f9fbe6e24c26e3e56c6b61d42006` (43 pendentes).
Nenhuma visibilidade, permissão, proteção, publicação, workflow externo
ou artefato foi alterado. Alertas e inspeção de conteúdo registraram
apenas contagens, tipos e localização. Complementa a
[revalidação de superfícies](vtx-302-revalidacao-superficies-2026-12-16.md),
a [cobertura de logs e artefatos](vtx-302-cobertura-logs-artefatos-2026-12-16.md),
a [cobertura contínua](vtx-302-cobertura-continua-2026-12-16.md) e o
[relatório de exposição pública](../auditorias/exposicao-publica-classificacao.md).

## 1. O inventário anterior estava incompleto

As rodadas anteriores inventariaram os repositórios **referenciados**
pelo `vtx-core` (quatro). O inventário do owner
(`GET /users/SamAlencar/repos?type=owner`) mostra **nove repositórios,
todos públicos, nenhum fork, nenhum arquivado**: os quatro conhecidos
mais `4medco-med-hub`, `acestep-runpod`, `percept-drive`, `pub-policy`
e `tek-token`, que nunca tinham entrado na matriz da VTX-302. O aceite
pede 100% das superfícies públicas identificadas; a partir desta rodada
a identificação parte do owner, não das referências, e
`scripts/auditar_superficies_publicas.py` passa a auditar os nove por
padrão na cobertura contínua.

## 2. Matriz dos nove (API, 2026-12-16)

| Repositório | Branch padrão | Branches | Workflows | Releases | Artefatos | Runs | Pages |
|---|---|---:|---:|---:|---:|---:|---|
| `SamAlencar/vtx-core` | `main` **protegida** | 573 | 12 | 0 | 686 | 4.026 | não |
| `SamAlencar/painel-central` | `main` não protegida | 2 | 4 | 0 | 3 | 187 | sim, workflow |
| `SamAlencar/vtx-acompanhamento` | `main` não protegida | 8 | 1 | 0 | 0 | 27 | não |
| `SamAlencar/plataforma-projetos` | `master` não protegida | 3 | 2 | 0 | 0 | 8 | não |
| `SamAlencar/4medco-med-hub` | `main` não protegida | 6 | 1 (`ci`) | 0 | 0 | 14 | não |
| `SamAlencar/acestep-runpod` | `main` não protegida | 1 | 2 | 0 | 10 `.dockerbuild` | 7 | não |
| `SamAlencar/percept-drive` | `main` não protegida | 1 | 0 | 1 (`v1.0.0`, 0 assets) | 0 | 0 | não |
| `SamAlencar/pub-policy` | `main` não protegida | 1 | 1 (Pages) | 0 | 0 | 1 | sim, legacy |
| `SamAlencar/tek-token` | `main` não protegida | 1 | 0 | 0 | 0 | 0 | não |

Totais: 699 artefatos e 4.270 runs somados. Nenhum dos nove declara
homepage. Só o `vtx-core` tem a branch padrão protegida; os outros oito
não têm proteção (achado B-09 ampliado).

## 3. Secret scanning e varreduras (somente leitura)

| Estado | Repositórios | Alertas abertos |
|---|---|---|
| Secret scanning + push protection **habilitados** | `painel-central`, `acestep-runpod`, `pub-policy`, `tek-token` | **0** nos quatro (API 200) |
| Secret scanning + push protection **desabilitados** (API 404) | `vtx-core`, `vtx-acompanhamento`, `plataforma-projetos`, `4medco-med-hub`, `percept-drive` | não consultável |

Code scanning sem análise nos nove (API 404) e Dependabot alerts
desabilitados nos nove (API 403). Habilitar qualquer um é mudança
administrativa: **A2 de Samuel**, não executada. O `4medco-med-hub`
(piloto referenciado pela VTX) entra no grupo sem secret scanning e sem
proteção de branch — mesmo risco já nomeado em B-07/B-09, agora com o
repositório do piloto incluído.

## 4. Inspeção de conteúdo (amostra nova, só contagens)

Artefatos baixados e escaneados localmente com o `contar_padroes` do
auditor, sem reproduzir valores:

| Artefato | Formato | Token/chave/CPF/bearer | E-mails |
|---|---|---:|---:|
| `acestep-runpod` `14001524135` (mais recente, 94.192 bytes) | gzip, 1.125.376 bytes descomprimidos | 0 | 7 |
| `acestep-runpod` `13804544650` (mais antigo, 103.928 bytes) | gzip, 1.441.280 bytes descomprimidos | 0 | 7 |
| `painel-central` `17026475443` (`github-pages` mais recente, 19.999 bytes) | zip, 8 entradas | 0 | 0 |

Os artefatos `.dockerbuild` do `acestep-runpod` não são ZIP: são gzip.
O auditor só tratava ZIP e os registraria como lacuna; nesta rodada
`escanear_zip` passou a descomprimir gzip com teto de 20 MB e escanear
por contagens, com teste. Os 7 e-mails por artefato são compatíveis com
metadados de build, sem reproduzir valores.

Logs escaneados inteiros, só contagens:

| Job | Linhas | Token/chave/CPF/bearer | Atribuições mascaradas | Não mascaradas | E-mails |
|---|---:|---:|---:|---:|---:|
| `4medco-med-hub` run `49835434058`, job `web` | 661 | 0 | 2 | 0 | 0 |
| `acestep-runpod` run `43346682927`, job `build (cosyvoice)` | 3.462 | 0 | 3 | 0 | 7 |
| `pub-policy` run `39121063125`, job `deploy` | 58 | 0 | 1 | 0 | 0 |

Amostra acumulada das rodadas: 7 de 699 artefatos e 11 logs de 4.270
runs. Ausência absoluta não é afirmada.

## 5. Classificação dos cinco novos

- `4medco-med-hub`: **interno exposto presumido** — piloto referenciado
  pela VTX, público, sem secret scanning e sem proteção de branch, na
  mesma situação de `plataforma-projetos` (B-07/B-09).
- `acestep-runpod`, `percept-drive`, `pub-policy`, `tek-token`:
  **público, intenção não registrada no `vtx-core`** — nenhum é
  referenciado pelo núcleo; três têm secret scanning habilitado com 0
  alertas, `percept-drive` não tem e mantém uma release pública sem
  assets. Confirmar se a exposição é intencional é decisão de Samuel;
  nada foi alterado.

## 6. Cobertura contínua ampliada

- `scripts/auditar_superficies_publicas.py`: padrão passa dos quatro
  referenciados para os nove públicos do owner; artefato gzip
  escaneado por contagens. Testes em
  `tests/test_auditar_superficies_publicas.py` (7 testes, incluindo a
  lista dos nove e o gzip).
- `.github/workflows/vtx-302-auditar-superficies.yml`: ganha
  `workflow_dispatch` somente-leitura (mesmas permissões, sem segredo
  configurado), para provar a cobertura sem esperar o agendamento das
  06:23 UTC — o workflow segue sem nenhum run até esta rodada. O
  disparo pós-merge fica com a coordenação; o produtor não mescla o
  próprio PR.
- Limite que continua: o token do job alcança o `vtx-core`; nos outros
  oito, endpoints que exigem permissão neles aparecem como lacunas
  nomeadas no relatório do run. Cobertura plena dos oito pelo
  agendamento exigiria token de leitura próprio (A2).

## 7. Estado da VTX-302

Achados B-01 a B-09 seguem válidos; B-09 passa a cobrir oito branches
padrão sem proteção e B-07 cinco repositórios sem secret scanning.
Novo achado **B-10 (médio)**: cinco repositórios públicos do owner
estavam fora do inventário, incluindo o piloto `4medco-med-hub` sem
secret scanning/proteção e o `pub-policy` com Pages legacy — risco de
superfície pública sem dono de auditoria; encaminhamento executado
nesta rodada (inventário do owner + cobertura contínua dos nove) e
restante A2 de Samuel (confirmar intenção dos quatro não referenciados;
habilitar secret scanning/proteção onde decidir). A VTX-302 permanece
**parcial nomeada** somente até essas decisões A2 e o primeiro run
comprovado da cobertura contínua. Sem custo, publicação, segredo, dado
pessoal ou mudança administrativa nesta rodada; ROADMAP inalterado
(status efetivo segue pendente).
