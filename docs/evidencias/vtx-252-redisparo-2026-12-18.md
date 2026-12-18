# VTX-252 — redisparo pós-merge da varredura e conserto do `bash -e` (2026-12-18)

Estado: **parcial nomeada, não concluída**. A VTX-252 segue
`em andamento`: o redisparo nomeado na evidência de supressão foi
executado, três históricos revalidaram limpos sem supressão
controlada pelo alvo, mas o job do `vtx-acompanhamento` falhou sem
saída sanitizada por um defeito do próprio workflow (corrigido
neste pacote, aguardando novo redisparo pós-merge). Escopo de
repositórios de clientes segue decisão de Samuel e rotação de
eventual achado real é A2 dele. Nenhum valor de segredo foi lido,
impresso ou registrado — só repositório, HEAD, contagem de commits,
job e conclusão.

## Redisparo executado

- Workflow `.github/workflows/vtx-252-varredura-historico.yml`
  disparado manualmente (`workflow_dispatch`) pela API, guardado
  pela HEAD exata da `main` do `vtx-core`:
  `dda13fd300ab`, com a supressão
  controlada pelo alvo desligada (configuração só padrão fora do
  alvo, ignore vazio, `gitleaks:allow` ignorado) e `--log-opts`
  forçando patch textual/de merge.
- Run `50402821878`, tentativa 1, criado em 2026-12-18T22:35:16Z,
  concluído em 2026-12-18T22:35:34Z, conclusão `failure` por um
  dos quatro jobs.
- Gitleaks 8.30.1 com SHA-256 fixado e conferido em cada job
  (`551f6fc83ea457d62a0d98237cbad105af8d557003051f41f3e7ca7b3f2470eb`),
  `detect --no-banner --redact`, checkout de cada alvo com
  `fetch-depth: 0` e sem credencial persistida, permissões mínimas
  `contents: read`, sem escrita e sem artefato.

## Resultado sanitizado por repositório

| Repositório | HEAD varrida | Commits no histórico | Achados | Job | Conclusão |
| --- | --- | ---: | ---: | --- | --- |
| `SamAlencar/plataforma-projetos` | `7fa44ca01fe1` | 61 | 0 | `155509381811` | `success` |
| `SamAlencar/4medco-med-hub` | `30b98e3a2231` | 20 | 0 | `155509381933` | `success` |
| `SamAlencar/painel-central` | `aeae7ccb10c5` | 114 | 0 | `155509381803` | `success` |
| `SamAlencar/vtx-acompanhamento` | não registrada (ver defeito) | não registrada | desconhecidos | `155509381401` | `failure` |

Os três jobs verdes registraram `achados: 0` e
`resultado: nenhum vazamento encontrado` na saída sanitizada: para
esses três históricos, o zero achados está revalidado sem
supressão controlada pelo alvo, até as HEADs acima. Para o
`vtx-acompanhamento`, esta evidência **não** reivindica zero
achados nem achado real: o resultado é desconhecido até o novo
redisparo.

## Defeito reproduzido e correção

O job do `vtx-acompanhamento` terminou com código 1 logo após a
conferência do checksum do Gitleaks, sem nenhuma linha sanitizada
(`repositorio:`, `head:`, `achados:`). Causa: o shell do passo roda
com `bash -e` (padrão do GitHub Actions) e o workflow capturava o
código do scanner com um comando solto seguido de
`codigo_gitleaks=$?`. Com achados presentes, o scanner sai com
código 1 (`--exit-code 1`) e o `bash -e` aborta o passo antes do
sanitizador: nenhuma saída sanitizada, nenhum resumo e a limpeza
do relatório/log brutos também não roda. O mesmo padrão existia na
captura do código do sanitizador (`codigo_resumo=$?` após o
heredoc), que abortaria antes da limpeza com saída 1 (achados) ou
2 (erro nomeado). Reprodução sintética local com `bash -e`
confirmou os dois comportamentos e o conserto.

Correção neste pacote, sem mudar escopo, matriz, permissões,
versão ou checksum do Gitleaks:

- `codigo_gitleaks=0` antes do scanner e captura com
  `|| codigo_gitleaks=$?`, preservando o código para o sanitizador
  decidir (0 limpo, 1 achados, outro erro nomeado);
- `codigo_resumo=0` antes do sanitizador e captura com
  `|| codigo_resumo=$?` no heredoc, garantindo que a limpeza do
  relatório/log brutos rode antes do `exit "$codigo_resumo"`;
- regressão em `tests/test_vtx252_varredura_historico.py`
  (`test_codigo_do_scanner_e_do_resumo_sobrevivem_ao_bash_e`):
  contrato textual das duas capturas e simulação executável sob
  `bash -e` para os códigos 0, 1 e 2, conferindo que a limpeza
  roda e o código final é preservado.

Local nesta rodada: 22/22 testes dos dois arquivos da VTX-252 em
árvore simulada, YAML do workflow válido e `py_compile` do teste; ruff
indisponível localmente e suíte completa não rodada localmente
(declarado); CI integral na HEAD exata do PR é a verificação
completa.

## Pendências nomeadas (parcial, não concluída)

- **Novo redisparo pós-merge (dono: coordenação)**: disparar o
  workflow na `main` após o merge deste conserto e registrar o
  resultado sanitizado do `vtx-acompanhamento` (regra, commit e
  contagem, se houver achados); só então o quarto histórico fica
  revalidado sem supressão controlada pelo alvo.
- **Escopo de repositórios de clientes (dono: Samuel)**: definir se
  há repositórios de clientes além dos cinco conhecidos da operação
  e como varrê-los; sem isso o aceite não fecha.
- **Rotação de eventual achado (dono: Samuel, A2)**: se o novo
  redisparo encontrar segredo real, a rotação/revogação é decisão
  A2 de Samuel, registrada de forma sanitizada, sem expor o valor.

Sem A2 executada, custo, publicação, segredo, dado real ou pessoal
ou mudança administrativa/de visibilidade nesta rodada. ROADMAP
sem mudança de status/contagem, só pelo gerador (paridade no gate
de CI). Produtor não mescla nem revisa o próprio PR; branch
congelada após abrir.

## Revisão independente (PR #807)

Sondagem limitada de variantes do mesmo mecanismo, só com
sintético, sem ler relatório/log bruto algum: redirecionamento do
scanner falhando já cai na captura `||` e no erro nomeado do
sanitizador, e código de scanner fora de 0/1 (inclusive sinal)
segue erro nomeado saída 2 com limpeza. Duas variantes reais
foram corrigidas no mesmo PR: o `mkdir` do diretório do Gitleaks
era o único passo de preparação sem guarda (falha sairia com
código 1 sem linha sanitizada; agora `|| exit 2`, como os
demais) e a limpeza `rm -f` sem guarda abortaria sob `bash -e`
mascarando o código do sanitizador (0 ou 2 virariam 1) antes do
`exit` final — agora falha da limpeza imprime erro sanitizado
nomeado, promove 0 para 2 e preserva 1/2. Regressão estendida
no mesmo teste (contrato textual e simulação executável da
limpeza falhando para os códigos 0, 1 e 2, só sintético).
Reuso do revisor: workflow, sanitizador, teste e evidência deste
pacote, sem duplicar; lacuna procurada e não encontrada: nenhum
outro comando do passo capaz de abortar antes da saída
sanitizada ou da limpeza. Ruff indisponível localmente
(declarado); lint no CI integral da HEAD final exata. Parcial
nomeada preservada, pendências inalteradas.

## Declaração de reuso

Reaproveitados sem duplicar: o workflow somente-leitura e o
sanitizador fail-closed já mesclados da VTX-252 (mesma versão e
checksum do Gitleaks, matriz dos quatro alvos, saída sanitizada),
os testes de contrato existentes estendidos no mesmo arquivo, as
evidências anteriores da tarefa
([vtx-252-supressao-alvo-2026-12-17.md](vtx-252-supressao-alvo-2026-12-17.md)
nomeava este redisparo;
[vtx-252-relatorio-varredura-2026-12-17.md](vtx-252-relatorio-varredura-2026-12-17.md)
é o formato do relatório sanitizado) e o plano
`docs/planos/2026-12-13-vtx-252.md`, atualizado com este
resultado. Lacuna procurada e não encontrada: nenhum registro
anterior de redisparo pós-supressão nem de tratamento do código 1
do scanner sob `bash -e` — o defeito só apareceu na execução real.
O código novo é só a captura dos códigos com `||`, a regressão e
esta reconciliação.
