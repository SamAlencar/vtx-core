# VTX-251 — monitoramento de falhas e inventário fora do Git (parcial nomeada, 2026-12-17)

Base: `main` `ab5eb598`. Já estavam na `main`: espelho + bundle +
restauração validada, métricas RPO/RTO observadas, retenção GFS da classe A
e ensaio local de restauração após perda simulada
(`docs/evidencias/vtx-251-ensaio-restauracao-2026-12-16.md`,
`docs/evidencias/vtx-251-retencao-bundles-2026-12-16.md`). Este incremento
fecha o restante executável sem decisão de Samuel: monitoramento de
falhas/defasagem e inventário/cobertura de ativos fora do Git. Não cria
repositório, conta nem destino; não altera visibilidade nem configuração
administrativa.

## Declaração de reuso

- Reusado sem alteração de comportamento: `scripts/backup.py`
  (manifesto, espelho, bundle, relatório JSON, retenção), o formato do
  relatório já gravado e o padrão de nome datado de bundle/relatório.
- Reusado: `knowledge/operacao/backup-e-restauracao.md` (classes A–E,
  frequência/retenção propostas) e `docs/planos/2026-12-13-vtx-251.md`.
- Novo: `verificar_saude()` + modo `--verificar` no mesmo script e 4 testes
  em `tests/test_backup.py`. Nenhuma dependência nova.

## O que foi implementado

- `python scripts/backup.py --verificar --destino <destino>` com
  `--manifesto` opcional (repositórios esperados) e
  `--idade-maxima-horas` (padrão 72, limiar de alerta, não meta de RPO).
  Somente-leitura: nunca apaga nem corrige.
- Saída JSON sanitizada (nomes, idades, alertas; sem caminho nem URL) e
  código 0 só quando saudável; qualquer alerta sai 1 (fail-closed).
- Alertas: destino ausente; sem relatório; relatório corrompido, defasado
  ou no futuro; repositório esperado fora do último relatório; falha
  registrada na última execução; integridade/restauração não registradas;
  bundle ausente ou tamanho divergente; snapshot defasado ou no futuro;
  bundle mais novo que o relatório (execução interrompida).
- Inventário/cobertura fora do Git no documento operacional: por ativo
  (rulesets/permissões, workflows, secrets/variáveis só por nome, issues/
  PRs/comentários, releases/anexos, wiki como repositório próprio, LFS,
  documentos externos, bases/dados de clientes), mecanismo definido,
  evidência esperada, dono e estado. Nenhuma classe B–E é declarada coberta
  por analogia com a classe A.

## Evidência real (ensaio local descartável, dados sintéticos)

Origem Git local sintética, manifesto de 1 repositório, destino temporário:

1. Backup pelo script: `status=ok`, snapshot
   `sintetico-20261217T063007.428180Z.bundle`, 338 bytes, 1 ref,
   integridade `git-fsck-e-bundle-verify-ok`, restauração `validada`,
   RTO observado 0,139 s (repositório minúsculo; não é meta/SLA).
2. `--verificar` com manifesto: `saudavel=true`, `alertas=[]`, saída 0.
3. `--verificar --idade-maxima-horas 0.0001` (limiar forçado):
   `saudavel=false`, alerta `snapshot_defasado`, saída 1.

## Testes

`tests/test_backup.py`: 4 testes novos de monitoramento (saudável ×
defasado; falha/ausência/corrupção; falha registrada e bundle órfão; CLI
saída 0/1 sem vazar caminho do destino) — 18/18 no arquivo, executados
localmente com `python3 -m unittest`. Ruff não está instalado no ambiente
do produtor (declarado; lint do CI confere na HEAD do PR). Suíte completa
não executada localmente (sem clone completo); CI integral na HEAD exata.

## Pendências nomeadas (VTX-251 segue em andamento, não concluída)

- Manifesto real e destino externo independente já disponível para a
  primeira execução operacional e restauração completa documentada com
  desvios (dono: Samuel; decisão registrada é espelho privado gratuito,
  sem custo novo — criar repositório/conta ou mudar visibilidade é dele;
  destino com custo é A2).
- Metas de RPO/RTO por classe e validação da frequência/retenção em
  operação (dono: Samuel, após ensaio representativo).
- Ativação das classes B–E com evidência própria (exportação de
  colaboração, inventário de nomes de secrets na conta, LFS se existir,
  bases/dados de clientes), sem custo/conta/dado pessoal sem decisão dele.

Sem custo, conta, credencial, segredo, dado pessoal ou alteração de
produção. Produtor não mescla nem revisa o próprio PR.

## Correção do revisor

Na revisão, três furos do fail-closed foram reproduzidos e corrigidos:
item duplicado no relatório (falha seguida de ok do mesmo repositório)
escondia a falha, item malformado/sem nome era ignorado em silêncio e
`--idade-maxima-horas` com `nan`/`inf` desligava o alerta de defasagem.
Agora duplicidade e item inválido alertam (`repositorio_duplicado`,
`relatorio_item_invalido`, nome validado pelo mesmo padrão do manifesto)
e idade máxima não finita é recusada; teste novo cobre os três casos
(19/19 em `tests/test_backup.py` local). Sincronização com a `main`
pós-VTX-227/VTX-302/VTX-282 por união de diário, mestre e frequência,
sem reversão, ROADMAP em paridade do gerador sem diff.
