# VTX-302 — terceiro endurecimento fail-closed do auditor (2026-12-17)

Rodada somente-leitura sobre a `main` `fc6625ed` do `vtx-core`, em
2026-12-17 (America/Sao_Paulo), sem duplicar os PRs abertos #695
(VTX-252), #696 (VTX-187) e #697 (VTX-227) nem as frentes do ChatGPT
desta rodada. O restante nomeado segue com dono Samuel (proteção de
branch B-09, intenção dos quatro não referenciados e token de leitura
para alertas); esta rodada fecha o restante executável sem A2
encontrado por sondagem adversarial sintética do próprio auditor.
Nenhuma visibilidade, permissão, proteção, publicação ou conteúdo de
repositório foi alterado; valores de segredo nunca foram impressos
nem gravados, só contagens, tipos e localização.

## Superfícies reverificadas somente-leitura

Inventário do owner pela API: nove repositórios, todos públicos,
nenhum fork, nenhum arquivado; Pages só em `painel-central` e
`pub-policy`; nenhum declara homepage. Secret scanning e push
protection `enabled` nos nove de nove (A2-2026-006/A2-2026-007);
Dependabot security updates `disabled` nos nove (habilitar é A2, não
executado). Mestre `em andamento`, diário 2026-12-17 uma entrada
`em andamento`, ROADMAP listando a VTX-302 entre as pendentes e
nenhuma decisão nova em `backlog/decisoes.yaml` liberando os itens
A2 restantes. Último run da cobertura contínua segue o agendado
`50063745192` com sucesso.

## Lacunas fail-open reproduzidas e fechadas

Sondagem adversarial de `scripts/auditar_superficies_publicas.py`
com amostras sintéticas reproduziu, antes da correção:

1. **Grafia disfarçada contava zero.** Chave privada em minúsculas,
   padrão partido por invisível (zero-width) ou código ANSI de log
   colorido, grafia fullwidth e chave de atribuição com invisível
   (`sen` + zero-width + `ha=`) passavam sem contagem. Agora a
   detecção normaliza o texto (NFKD sem marcas/invisíveis/controles,
   ANSI removido) só para contar, sem ecoar trecho, e a chave
   privada é insensível a caixa.
2. **Documento sem formatação contava zero.** CPF/CNPJ só com
   pontuação eram achado; sem formatação ou agrupado com espaços
   passava. Agora candidato de 11/14 dígitos só conta com dígito
   verificador válido e não repetido, para identificador comum não
   virar achado. E-mail ofuscado (`[at]`/`arroba`, `[dot]`/`ponto`)
   agora conta (continua só contagem, não achado).
3. **Atribuição em outras formas passava.** `X-Api-Key:`, `api key:`,
   XML (`<password>…</password>`), `Authorization:` com valor opaco,
   `Cookie: session=…`, `encryptionKey=` e `chave_api=` contavam
   zero. Agora a chave aceita espaço/ponto, XML é lido e os
   segmentos `authorization`/`cookie`/`session`/`chave` e `key` com
   qualificador de credencial contam — sem disparar em
   `token_count`, `public_key` ou `primary_key`.
4. **Credencial em URL não era achado.** `https://usuario:senha@host`
   só contava como e-mail. Agora é achado confirmado
   (`credencial_url`), salvo placeholder/referência/máscara
   (`pass`, `example`, `***` e afins continuam fora).
5. **Nome ecoava dado pessoal.** E-mail em nome de entrada de
   artefato era listado no relatório, e nome de artefato, de
   workflow/caminho, de job e tipo de alerta eram ecoados sem
   conferência. Agora todos passam pelo nome seguro: padrão ou
   e-mail é contado e o nome sai como marcador.
6. **Tipo malformado confirmava proteção.** `protected: "false"`
   (texto) era lido por `bool()` como branch protegida, `has_pages`
   não booleano virava Pages, `expired`/`size_in_bytes`/`id` fora do
   tipo eram aceitos, resposta de runs sem
   `workflow_runs`/`total_count` válido saía como zero e
   `total_count` divergente da lista paginada saía como total.
   Agora só booleano/inteiro exato confirma; o resto é lacuna
   nomeada (B-09 incluído) ou status de paginação inválido, nunca
   ausência alegada.

## Testes e limites

`tests/test_vtx302_auditor_superficies.py` ganha 5 regressões
sintéticas dos itens acima e 2 do revisor (29 testes no arquivo; 36 com
`tests/test_auditar_superficies_publicas.py`, executados localmente
pelo produtor, todos verdes). Ruff indisponível local (declarado);
CI integral na HEAD exata decide. Limites declarados: a amostra
continua sendo amostra (1 artefato e 1 log por repositório, cauda de
400 linhas, primeiro job do run); ausência absoluta não é afirmada.

## Correção do revisor independente

Sondagem sintética do revisor reproduziu variantes do mesmo mecanismo
ainda abertas e fechou no mesmo auditor: homóglifo cirílico/grego,
entidade HTML, percent-encoding, escape JSON, CDATA e namespace XML,
atribuição com seta ou tabela Markdown, grafia leet, `passphrase`/`pwd`,
bearer/basic curtos opacos (prosa `bearer/basic authentication` fora),
credencial em URL sem usuário ou só com token, CPF/CNPJ com outros
separadores, e-mail `at`/`dot` e `(arroba)`/`(ponto)`, telefone
brasileiro formatado como achado e nome com telefone sem ecoar,
superfícies ecoadas só por enum conhecido ou nome seguro
(visibilidade, branch padrão, estado de workflow, status de análise,
inventário do owner e tipo de alerta com padrão contado sem ecoar),
item malformado de workflow como lacuna, `total_count` que muda entre
páginas e runs divergente da página como malformado. Sem sobrebloquear
`token_count`, `chave_primaria`/`chave_publica`, URL de exemplo nem
`https://git@github.com`. Sincronização em união sem reversão sobre a
main com os merges dos PRs #698/VTX-094 e #697/VTX-227, preservando
diário, mestre e frequência dessas tarefas.

## Estado da VTX-302

VTX-302 permanece **parcial nomeada**, sem conclusão: proteção de
branch B-09 nas oito branches padrão, intenção individual dos quatro
não referenciados (`acestep-runpod`, `percept-drive`, `pub-policy`,
`tek-token`) e token de leitura para alertas no agendamento são
decisões A2 de Samuel, não executadas aqui. ROADMAP sem diff
esperado (status efetivo, título e entregável inalterados);
regeneração somente por `scripts/gerar_roadmap.py`, paridade no gate
qualidade. Produtor não mescla nem revisa o próprio PR.

## Declaração de reuso

Reaproveitados: `scripts/auditar_superficies_publicas.py` e
`.github/workflows/vtx-302-auditar-superficies.yml` existentes (o
workflow não muda: mesmas permissões somente-leitura, sem segredo),
o helper `custom.github-vtx` da coordenação para as leituras e as
evidências anteriores da VTX-302 como base. Nenhum código novo de
auditoria foi criado; o pacote endurece o auditor existente e
adiciona teste, evidência, seção no relatório e reconciliação.

## Correção do revisor (continuidade, CI vermelho)

A HEAD `0dfec666` ficou vermelha em `unittest`/`qualidade`/
`ci-required`. Causas e correções, sem ampliar escopo:

- `unittest`: a fixture antiga de
  `tests/test_auditar_superficies_publicas.py` declarava
  `total_count: 7` com um único run na página; com o contrato
  fail-closed de runs divergente da página, a amostra de logs
  saía vazia (`IndexError`). A fixture passa a declarar
  `total_count: 1`, coerente com a página devolvida; o auditor
  não foi afrouxado. Reproduzido localmente antes (36 testes,
  1 erro) e verde depois nos dois arquivos da tarefa.
- `qualidade`/Gitleaks: a varredura examina todas as refs e os
  2 achados restantes são o conjunto sintético VTX-081
  (`generic-api-key` em `tests/test_vtx081_skills_arsenal.py`,
  valores já mesclados no PR #692 e readicionados pelo commit de
  restauração da sincronização do PR #696). Correção na fonte e
  na união exata: o teste VTX-081 passa a montar os dois valores
  em tempo de execução (valor exato preservado) e o
  `.gitleaksignore` ganha os fingerprints exatos desse conjunto,
  unindo-se aos do próprio PR #701. Sem `gitleaks:allow`, sem
  afrouxar regra, nenhum segredo real.

VTX-302 segue parcial nomeada; pendências A2 de Samuel
inalteradas (B-09, intenção dos quatro não referenciados e token
de leitura para alertas). Ruff indisponível local (declarado);
CI integral na HEAD final exata decide.

## Correção do revisor (continuidade 2, CI vermelho)

A HEAD `6106a4c3` ficou vermelha só em `qualidade`/`ci-required`
(`unittest` verde: a fixture de runs da continuidade anterior
resolveu o erro de `amostra_logs`). Causa: um terceiro conjunto
sintético entrou nas refs depois da união anterior — valores de
teste do revisor final do PR #696 (`generic-api-key` em
`tests/test_vtx187_migracao.py`, commit `55ae7bc5`). Como a
varredura examina todas as refs, cada branch sem a união dos três
conjuntos fica vermelha, inclusive a `main`. Correção neste PR:
união dos fingerprints exatos desse conjunto no `.gitleaksignore`,
sem `gitleaks:allow` nem regra afrouxada; a correção na fonte
(montar os valores em tempo de execução) é do PR dono. Nenhum
segredo real.

Sondagem sintética desta continuidade também reproduziu variante
do mesmo mecanismo ainda aberta: grafia leet com `@`/`$` na chave
(`p@ssw0rd`, `s3nh@`, `client_$ecret`, `$enha`) contava zero,
porque a regex de atribuição excluía esses caracteres da chave,
embora a classificação já os traduzisse. A chave capturada passa
a incluí-los e `$` inicial de variável classifica pelo restante,
sem sobrebloquear `token_count`, `public_key`/`chave_primaria`,
prosa `bearer/basic authentication` nem URL de exemplo. Regressões
sintéticas no mesmo teste (29 testes no arquivo; 36 com o contrato
da cobertura contínua, locais verdes). Ruff indisponível local
(declarado); CI integral na HEAD final exata decide. VTX-302 segue
parcial nomeada; pendências A2 de Samuel inalteradas.

## Revisão (continuidade 3, sincronização pós-#700)

A HEAD `4846bf7b` tinha CI integral verde (22/22), mas a `main`
avançou com os merges dos PRs #702/VTX-152 e #700/VTX-154, depois
o #704/VTX-030 e depois o #699/VTX-147, e o PR ficou `dirty`. Sincronização em união sem reversão sobre a `main`
`6b016615`: diário/mestre/frequência preservando VTX-154,
VTX-030, VTX-147 e VTX-302 (registros verbatim, ids únicos) e `.gitleaksignore`
da `main` (fingerprints exatos idênticos aos da branch, só
comentários a mais; sem `gitleaks:allow`, sem afrouxar regra).

Sondagem adversarial sintética desta continuidade reproduziu
variantes do mesmo mecanismo ainda abertas, fechadas no mesmo
auditor com regressões sintéticas:

- sinônimo em português (`segredo`, `credenciais`, `autenticacao`,
  `codigo_secreto`) contava zero;
- esquema como chave de atribuição (`bearer=valor`, `basic=valor`)
  e seta simples (`senha -> valor`) contavam zero;
- chave privada separada por tabulação contava zero;
- senha de URL com `@` percent-encoded era partida pela
  normalização e escapava da contagem de `credencial_url`;
- `bytes`/`run_id` malformados de artefato (texto livre da API)
  eram ecoados no relatório; agora só inteiro exato é ecoado.

Sem sobrebloquear prosa `bearer/basic authentication`,
`segredo_count`, `token_count`, `public_key`/`chave_primaria` nem
URL de exemplo. Ruff indisponível local (declarado); CI integral
na HEAD final exata decide. VTX-302 segue parcial nomeada;
pendências A2 de Samuel inalteradas (B-09, intenção dos quatro
não referenciados e token de leitura para alertas).
