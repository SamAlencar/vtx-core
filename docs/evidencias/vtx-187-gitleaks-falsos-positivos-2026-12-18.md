# VTX-187 — falsos positivos do Gitleaks que travavam todos os PRs (2026-12-18)

Diagnóstico e conserto do vermelho geral do gate `qualidade`
(`ci-required` em consequência) em todos os PRs abertos do
`vtx-core` na madrugada de 2026-12-18, com a `main`
`5497da9786eec1424d5cffffa85ef08f44321c64` verde. Nenhum valor
suspeito é reproduzido neste documento: só commit, arquivo, linha e
regra.

## Origem isolada

O job `qualidade` faz checkout com `fetch-depth: 0` e roda
`gitleaks detect --no-banner --redact` sem `--log-opts`, varrendo o
histórico de todas as refs. Um achado numa branch derruba o gate de
todos os PRs, inclusive os que não tocam o arquivo.

Método: Gitleaks 8.30.1 (mesma versão e SHA-256 pinados no
workflow) executado localmente, com `--redact`, sobre as linhas
adicionadas de cada commit dos 13 PRs abertos desde 2026-12-18
04:40 UTC, buscadas pela API do helper (`commit-patch`), com a
numeração de linha do arquivo novo preservada. Resultado: exatamente
2 achados, batendo com o `leaks found: 2` do log do job do PR #760
(3.435 commits varridos); antes do segundo commit era
`leaks found: 1`.

1. Commit `eb74496faf9a29fa5eef9958065823fe25524d2e` do PR #759
   (VTX-187), arquivo
   `docs/evidencias/vtx-187-migracao-documentacao-2026-12-17.md`,
   linha 485, regra `generic-api-key`: o valor é o SHA público da
   `main` (merge do PR #752) citado logo após a palavra API na frase
   de reverificação. Hash de commit público não é segredo.
2. Commit `5574bcf31cfefe656332dfc610b5efe36fa275d2` do PR #759
   (VTX-187, correção do revisor), arquivo
   `tests/test_vtx187_migracao.py`, linha 481, regra
   `generic-api-key`: valor sintético de teste após palavra de
   credencial numa mutação do contrato do manifesto. O mesmo valor
   já existe na versão da `main` do arquivo sob outro prefixo; é
   fixture declarada, não credencial real.

Nenhum dos dois é segredo real; nada a revogar ou rotacionar.

## Conserto

Dois fingerprints exatos acrescentados ao `.gitleaksignore`, sem
enfraquecer regra alguma e sem `gitleaks:allow`:

```text
eb74496faf9a29fa5eef9958065823fe25524d2e:docs/evidencias/vtx-187-migracao-documentacao-2026-12-17.md:generic-api-key:485
5574bcf31cfefe656332dfc610b5efe36fa275d2:tests/test_vtx187_migracao.py:generic-api-key:481
```

Observação: o fingerprint acrescentado no PR #760 para o commit
`6fbe3f83` do PR #754 (VTX-292) não corresponde a achado algum na
varredura das linhas adicionadas desse commit e não destravou o
gate (o job do próprio PR #760 seguiu com `leaks found: 2`). O
revisor do PR #760 deve removê-lo na sincronização, para não deixar
supressão sem achado correspondente.

## O que falta para destravar os PRs abertos

Mesclar este PR na `main` e cada revisor sincronizar a sua branch
em união sem reversão (o checkout do gate lê o `.gitleaksignore` da
branch do PR). Na sincronização do PR #759, o revisor deve também
trocar a grafia das duas linhas na fonte (montar o valor sintético
em tempo de execução e não citar SHA logo após a palavra API), para
um commit futuro que readicione essas linhas não gerar fingerprint
novo. A VTX-187 segue parcial nomeada como estava; este conserto
não fecha nem avança o aceite dela.

## Declaração de reuso

Reaproveitados: `.gitleaksignore` (padrão de fingerprint exato com
justificativa, já usado nos PRs #502/#507/#605/#667/#685/#696/#701/
#702), `.github/workflows/testes.yml` (versão e SHA-256 do Gitleaks
e o comando do gate), `tests/test_gitleaks_workflow.py` (contrato
do download pinado) e o esquema de
`registro/frequencia-acesso/esquema.json`. Lacuna: o log do gate
com `--redact` não nomeia commit/arquivo do achado, o que obrigou a
varredura local commit a commit; nenhuma ferramenta do repositório
faz esse isolamento hoje.
