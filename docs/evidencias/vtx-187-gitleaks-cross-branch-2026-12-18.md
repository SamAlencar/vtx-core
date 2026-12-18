# VTX-187 — falsos positivos cross-branch do Gitleaks (2026-12-18)

Diagnóstico e conserto do vermelho do gate `qualidade`
(`ci-required` em consequência) nos 11 PRs abertos do `vtx-core`
na rodada watchdog das 14:20 de 2026-12-18, com a `main`
`26c864ac` verde. Nenhum valor suspeito é reproduzido neste
documento: só commit curto, arquivo, linha e regra.

## Origem isolada

O job `qualidade` faz checkout com `fetch-depth: 0` e roda o
Gitleaks 8.30.1 sem `--log-opts`, varrendo o histórico de todas
as refs. Um achado numa branch derruba o gate de todos os PRs,
inclusive os que não tocam o arquivo. O log do job do PR #787
(HEAD `9d4f70bb`) registrou `leaks found: 2`, com o `--redact`
sem nomear commit nem arquivo.

Método, o mesmo da evidência anterior de falsos positivos:
Gitleaks 8.30.1 executado localmente, com `--redact`, sobre as
linhas adicionadas de cada commit dos PRs abertos desde
2026-12-18 15:30 UTC, buscadas pela API do helper
(`commit-patch`), com a numeração de linha do arquivo novo
preservada. Resultado: exatamente 2 achados, batendo com o log
do gate; antes do segundo commit era `leaks found: 1`.

1. Commit `2687a27f` do PR #804 (VTX-187), arquivo
   `docs/evidencias/vtx-187-migracao-documentacao-2026-12-17.md`,
   linha 738, regra `sourcegraph-access-token`: o valor é o SHA
   público da `main` (merge do PR #802) citado na evidência do
   produtor. Hash de commit público não é segredo.
2. Commit `eed92035` do PR #788 (VTX-081), arquivo
   `docs/evidencias/vtx-081-followup-superficies-2026-12-18.md`,
   linha 685, regra `sourcegraph-access-token`: o valor é o SHA
   público do commit do produtor do PR #804, citado na
   evidência ao registrar o fingerprint do primeiro achado.
   Hash de commit público não é segredo.

Nenhum dos dois é segredo real; nada a revogar ou rotacionar.
A regra dispara em qualquer hex de 40 citado por extenso, por
isso a fonte deve citar só o SHA curto, como já fazem as
correções dos PRs donos.

## Conserto

Dois fingerprints exatos acrescentados ao `.gitleaksignore`,
sem afrouxar regra alguma e sem `gitleaks:allow`: o do commit
`2687a27f` na linha 738 da evidência da VTX-187 e o do commit
`eed92035` na linha 685 da evidência da VTX-081, ambos na regra
`sourcegraph-access-token`.

Fingerprints acrescentados nas branches dos PRs abertos sem
achado correspondente na varredura (por exemplo os dos commits
`5b8852f7` e `9708afb4`) não entram aqui: supressão sem achado
não destrava o gate e deve sair na sincronização de cada PR
dono. Depois do merge deste conserto na `main`, cada revisor
sincroniza a sua branch em união sem reversão, pois o checkout
do gate lê o `.gitleaksignore` da branch do PR. A VTX-187 segue
parcial nomeada como estava; este conserto não fecha nem avança
o aceite dela, cuja pendência segue com Samuel (destino privado
ou autorização expressa para migrar os documentos internos).

## Declaração de reuso

Reaproveitados: `.gitleaksignore` (padrão de fingerprint exato
com justificativa), a evidência anterior
`docs/evidencias/vtx-187-gitleaks-falsos-positivos-2026-12-18.md`
(método de isolamento commit a commit e formato do pacote),
`.github/workflows/testes.yml` (versão do Gitleaks e comando do
gate), `knowledge/INDEX.md` (entrada da evidência) e o esquema
de `registro/frequencia-acesso/esquema.json`. Lacuna: o log do
gate com `--redact` não nomeia commit/arquivo do achado, o que
obrigou a varredura local commit a commit; nenhuma ferramenta
do repositório faz esse isolamento hoje.
