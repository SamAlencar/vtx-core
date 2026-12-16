# VTX-251 — Ensaio de restauração em repositório descartável (2026-12-16)

Parcial nomeada: este ensaio é local e sintético. Não comprova backup externo
operacional nem promove a VTX-251, que segue `em andamento`.

## Procedimento ensaiado

1. Repositório de origem sintético local (bare + trabalho): 2 commits na
   `main` (`arquivo.txt` e `docs/guia.md`), branch `feature` e tag `v1.0`.
2. Backup pelo script existente: `scripts/backup.py --manifesto <local>
   --destino <local>` (espelho + bundle datado + verificação interna).
3. Perda simulada: origem, cópia de trabalho e espelho removidos; restou
   apenas o arquivo `.bundle` e o relatório JSON.
4. Restauração em repositório descartável não-bare só a partir do bundle:
   `git clone -b main <bundle> restaurado`, seguida de
   `git fsck --full --strict` e `git bundle verify`.
5. Conferência: HEAD, branch atual, hashes SHA-256 dos arquivos, conteúdo da
   branch `feature` e presença da tag.

Achado do ensaio: o bundle de espelho não carrega HEAD simbólico utilizável
para o clone escolher a branch sozinho (clone sem `-b` abre sem checkout).
A restauração documentada escolhe a branch explicitamente com `-b main`
(ou a branch desejada); o teste fixa esse comportamento.

## Resultado observado (execução local do produtor, 2026-12-16)

Dados sintéticos; nenhum caminho, URL ou dado real registrado.

```json
{
  "codigo_backup": 0,
  "duracao_backup_s": 0.383,
  "bundle_bytes": 971,
  "refs": 3,
  "integridade": "git-fsck-e-bundle-verify-ok",
  "restauracao_interna": "validada",
  "rpo_observado_s": 0.418,
  "rto_interno_s": 0.168,
  "duracao_restauracao_descartavel_s": 0.185,
  "head_esperado": "edaa4a6b44c27bcd0aecbc8ac6346845454888d4",
  "head_restaurado": "edaa4a6b44c27bcd0aecbc8ac6346845454888d4",
  "branch": "main",
  "hashes_iguais": true,
  "feature_ok": true,
  "tag_ok": true
}
```

Os tempos são observações de um repositório sintético minúsculo: não são
meta nem SLA de RPO/RTO.

## Evidência reproduzível

`tests/test_backup.py` ganhou dois testes (10 no arquivo, todos verdes
localmente antes do push; CI na HEAD final é o veredito):

- `test_ensaio_restauracao_em_repo_descartavel_apos_perda_da_origem`:
  repete o procedimento acima e afirma código 0, relatório `ok`, integridade
  e restauração interna validadas, HEAD idêntico, branch `main`, hashes dos
  arquivos iguais, branch `feature` e tag recuperáveis após a perda simulada.
- `test_bundle_corrompido_falha_na_restauracao`: bundle truncado à metade
  faz o clone de restauração falhar — corrupção não restaura em silêncio.

## Pendências nomeadas (donos)

- Manifesto real autorizado e destino externo independente já disponível:
  Samuel (destino com custo é A2).
- Metas de RPO/RTO por classe e classificação/frequência/retenção validadas:
  Samuel, após ensaio representativo.
- Inventário/cobertura de ativos fora do Git e restauração operacional
  documentada sobre o manifesto real: dependem dos itens acima.

Sem custo, deploy, segredo, dado pessoal ou destino externo neste incremento.
Produtor não mescla o próprio PR.
