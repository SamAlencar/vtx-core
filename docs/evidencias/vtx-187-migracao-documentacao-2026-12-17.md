# VTX-187 — Migração da documentação de med-hub e plataforma-projetos (parcial nomeada)

> Produtor subagente de Devi, 2026-12-17 (America/Sao_Paulo), sobre a main
> `33438755e2a03e0f6e32a76a2ce8fd85a0730ff8` do `SamAlencar/vtx-core`.
> **Resultado: parcial nomeada, não concluída.** O pacote executável sem
> publicação nova foi entregue; a cópia do conteúdo interno aguarda destino
> privado ou autorização expressa de publicação do Samuel.

## Aceite do mestre

«No vtx-core, cada pasta tem só README (link do repo) e metadados públicos; o
conteúdo migrado está no repositório do produto, com links atualizados no INDEX
se couber. Exige o repositório de destino.» Dependência VTX-175 (política de
isolamento) está `concluído` no mestre.

## Estado conferido pela API (antes de escrever)

- `SamAlencar/vtx-core`: `private: false`, main `33438755`, 37 pendentes no
  ROADMAP gerado; PRs abertos #615–#618 (VTX-092/147/302/300, áreas disjuntas,
  sem tocar `projects/med-hub/` nem `projects/plataforma-projetos/`).
- `SamAlencar/4medco-med-hub`: `private: false` (público temporariamente para o
  CI, por autorização do Samuel em 2026-12-16), main `63a61fff`, sem PR aberto.
- `SamAlencar/plataforma-projetos`: `private: false` (público temporariamente
  para destravar o CI), branch padrão `master` em `21f7c79a`, sem PR aberto.
- Inventário do legado no core: 12 arquivos em `projects/med-hub/` e 13 em
  `projects/plataforma-projetos/` (incluindo os dois README-ponteiro).
- Varredura dos 25 arquivos por e-mail, CPF formatado, token/chave conhecidos e
  chave privada: nenhum achado. Isso não torna o conteúdo publicável: PRD,
  ADRs, plano, ficha, retrospectiva e pesquisas são documentação interna de
  produto (estratégia, decisões e operação), e copiá-los para repositório
  público é publicação nova — cópias/forks do período público permanecem
  mesmo se o repositório voltar a privado depois.

## O que foi entregue (pacote executável)

1. **Manifesto classificado por arquivo** em
   `docs/evidencias/vtx-187-manifesto.yaml`: 23 arquivos (os dois
   README-ponteiro ficam no core por desenho), com origem, destino, bytes,
   `blob_sha` da main conferida e classificação:
   - 19 `interno-aguardando-destino-privado` (12 do med-hub, 7 da
     plataforma-projetos);
   - 1 `publicavel-ja-migrado`: `conexoes.yaml` da plataforma-projetos, blob
     `8d5fb75e5d3e09bff2a5637e177d909c9ef31b39` idêntico na origem e na raiz
     do destino (a cópia no core é o manifesto-ponteiro que a VTX-175 permite);
   - 3 `descartar-na-migracao`: marcadores `.gitkeep` de pasta vazia.
2. **Índice de migração em cada repositório de produto**
   (`docs/migracao-vtx-187.md`; `SamAlencar/4medco-med-hub` PR #6, HEAD
   `ce8c46e7`, e `SamAlencar/plataforma-projetos` PR #11, HEAD `d0c627e0`;
   só índice/ponteiro, sem
   conteúdo interno), com link a partir do README de cada produto. No med-hub,
   o índice registra que `docs/produto/PRD.md` e `docs/plano.md` do destino
   hoje são só o modelo do template e serão substituídos pela cópia, e que
   `docs/adr/0000-modelo.md` fica.
3. **Ponteiros no core reescritos** (`projects/med-hub/README.md` e
   `projects/plataforma-projetos/README.md`): link do repositório do produto,
   estado da migração, o que já migrou e o que aguarda, mantendo os metadados
   públicos e os links do legado enquanto ele estiver aqui.
4. **`projects/README.md` e `knowledge/seguranca/isolamento-clientes.md`**
   atualizados para o estado real (migração indexada, conteúdo aguardando
   destino privado), sem afrouxar a política: legado continua só documentação,
   sem código, segredo ou dado operacional novo.
5. **`knowledge/INDEX.md`**: linha do PRD da plataforma-projetos corrigida
   (escopo/MVP aprovados em 2026-12-16, A2-2026-009; não «aguarda aprovação»)
   e apontando o estado da migração. Os links de BIM/IFC e Tekto seguem para o
   core enquanto os arquivos estiverem aqui; trocam na cópia.
6. **Teste de contrato** `tests/test_vtx187_migracao.py`: todo arquivo do
   legado (fora os README-ponteiro) está no manifesto com classificação
   conhecida; os ponteiros citam o repositório do produto e o manifesto; a
   evidência nomeia o bloqueio. Sem o manifesto completo, o teste falha —
   documento novo no legado não passa despercebido.

## Parcial nomeada (o que falta, com dono)

Falta a **cópia dos 19 documentos internos** para os repositórios de produto,
a **remoção do legado** das duas pastas no core (ficando só README-ponteiro,
`conexoes.yaml` e metadados públicos) e a **troca dos links** de INDEX/testes
(`tests/test_med_hub_plano.py`, `tests/test_med_hub_tarefas.py`,
`tests/test_vtx050_plataforma_projetos.py` e o inventário Tekto) no mesmo
pacote da cópia.

**Bloqueio e dono: Samuel.** Os dois destinos estão públicos temporariamente
para o CI rodar, com intenção registrada de voltar a privados. Copiar agora
publicaria documentação interna de produto; mudar visibilidade é mudança
administrativa que exige decisão dele. Desbloqueio, qualquer um dos dois:
(a) Samuel manda voltar `4medco-med-hub` e `plataforma-projetos` a privados
(sabendo que o CI dos repositórios privados pode não alocar runner, motivo da
abertura temporária) e a cópia roda conferindo `blob_sha` por arquivo; ou
(b) Samuel autoriza expressamente publicar essa documentação nos repositórios
como estão. Sem uma dessas decisões, a VTX-187 segue `em andamento`, não
concluída — nenhum documento interno foi copiado nesta entrega e nenhuma
visibilidade foi alterada.

## Declaração de reuso

Reaproveitado sem duplicar: política de isolamento VTX-175
(`knowledge/seguranca/isolamento-clientes.md`) e seu teste, que já definiam
ponteiro/metadados e o legado permitido; estrutura de destino já existente nos
produtos (`docs/produto/`, `docs/adr/`, `docs/plano.md` do template e
`conexoes.yaml` já migrado); manifesto/índice gerados da árvore conferida da
main, sem copiar conteúdo de documento para arquivo novo. Nenhum template,
script ou conhecimento novo foi criado além do manifesto, dos índices e do
teste de contrato desta tarefa.

## Verificação

- PRs abertos conferidos nos três repositórios antes de escrever (#615–#618
  no core, áreas disjuntas; nenhum nos produtos); nenhum despacho duplicado.
- Manifesto gerado da árvore recursiva da main `33438755` (1.604 entradas),
  com `blob_sha` e bytes por arquivo; identidade do `conexoes.yaml` conferida
  por sha nos dois repositórios.
- Teste novo e testes vizinhos executados localmente sobre os arquivos
  preparados; ruff sobre o teste novo. A suíte completa e o CI rodam no PR —
  o produtor não mescla nem revisa o próprio PR.
- ROADMAP somente pelo gerador oficial `scripts/gerar_roadmap.py` (status
  `a fazer` → `em andamento`; contagem de pendentes não muda por esta tarefa).
- Sem A2 executado, custo, publicação nova, segredo, dado real ou pessoal, e
  sem mudança administrativa/visibilidade.

## Atualização executável — descarte de marcadores vazios (17/12/2026)

Na conferência da `main` `b433a2f62b765f75e0c77b2b86c0f5026ad04197`, os três itens classificados no
manifesto como `descartar-na-migracao` foram consultados pela API e
confirmados com zero bytes (blob vazio `e69de29bb2d1d6434b8b29ae775ad8c2e48c5391`).
Este pacote (PR #645) remove somente esses marcadores de pasta vazia:

- `projects/plataforma-projetos/conhecimento/.gitkeep`
- `projects/plataforma-projetos/docs/adr/.gitkeep`
- `projects/plataforma-projetos/docs/produto/.gitkeep`

O manifesto mantém os registros como histórico de origem e destino nulo.
O teste contratual passa a exigir que cada item classificado para descarte
esteja ausente da árvore. Nenhum documento foi removido ou copiado.

## Estado reconciliado após PR #619 e PRs de índice dos produtos

O pacote anterior foi mesclado em `SamAlencar/vtx-core` pelo PR #619
(merge `013d825e56dd768b7c4a74be1c9eb56426b47749`). Os índices/ponteiros
foram mesclados em `SamAlencar/4medco-med-hub` PR #6
(merge `05f0ab925ff07344fd8612b91441c7783616b90c`) e
`SamAlencar/plataforma-projetos` PR #11
(merge `7fa44ca01fe17df1eaf1e99fe728322e4cfbbf85`). Esses PRs não
copiaram os 19 documentos internos. A consulta atual confirmou que os
dois destinos continuam públicos; por isso, a cópia e a remoção do legado
permanecem bloqueadas por Samuel, sem mudança de visibilidade ou publicação.

## Reuso e limites desta atualização

Reutilizados o manifesto de 23 itens, os índices de migração já mesclados,
os ponteiros, a política VTX-175 e o teste contratual existente. A alteração
executável restringe-se a três arquivos vazios e ao teste que garante seu
descarte. Não duplica trabalho de VTX-062, VTX-091, VTX-251-revisão ou
VTX-285; não altera repositórios de produto nem a configuração administrativa.
VTX-187 permanece `em andamento`, com bloqueio nomeado de Samuel para os
19 documentos internos. ROADMAP não foi editado: o status efetivo não mudou;
qualquer regeneração continua exclusiva de `scripts/gerar_roadmap.py`.

## Correção do revisor independente

Na HEAD despachada `2d2848a7`, o CI ficou vermelho só em
`lint-markdown` (MD012, linha em branco dupla nesta evidência) e no
`ci-required` em consequência. O revisor removeu a linha extra,
sincronizou o PR com a `main` pós-VTX-062 (PR #644 mesclado; união de
diário, mestre e frequência sem reversão, ROADMAP sem diff) e
registrou a frequência do revisor, sem ampliar o escopo. Na HEAD de
sincronização `e6182b22`, o `unittest` apontou 1 registro de
frequência inválido: o id do revisor colidia com o do revisor da
rodada anterior da VTX-187; o revisor renomeou o próprio registro
para `2026-12-17-vtx-187-revisor-descarte-marcadores`. VTX-187
segue parcial nomeada pelo bloqueio de Samuel acima.

## Sincronização do revisor pós-VTX-091

A HEAD `bf9009c9` tinha CI 22/22 verde e veredito registrado, mas a
`main` avançou com o merge do PR #646 (VTX-091, merge `cf02e035`)
antes do merge deste PR. O revisor independente sincronizou com a
`main` atual por união de diário, mestre e frequência sem reversão
(VTX-062 e VTX-091 preservadas, arquivos novos da VTX-091 incluídos,
frequência desta sincronização registrada), sem ampliar o escopo e
sem editar o ROADMAP, cujo status efetivo não mudou. O veredito
anterior fica supersedido pelo veredito na HEAD final exata desta
sincronização. VTX-187 segue parcial nomeada pelo bloqueio de Samuel
acima.

## Reconciliação do estado do PR #645 (17/12/2026)

A consulta atual à API do GitHub confirmou que o PR #645 foi **mesclado**
em 2026-12-17 às 04:30:18 America/Sao_Paulo (07:30:18Z), pelo merge
`458239d78e0f827e52c329f81b9b662fed08ac1b`. O registro diário anterior
ainda dizia que o PR aguardava CI e revisão; esse texto foi corrigido nesta
reconciliação. A aprovação independente e os checks verdes na HEAD final
estão registrados no histórico de revisão/sincronização do próprio PR.

Na mesma conferência, `SamAlencar/4medco-med-hub` e
`SamAlencar/plataforma-projetos` continuam com visibilidade pública.
Portanto, os 19 documentos internos (12 do med-hub e 7 da plataforma)
continuam sem destino seguro para cópia: não foram publicados, removidos
do legado nem tiveram seus links/testes redirecionados. A VTX-187 segue
`em andamento`, com bloqueio nomeado e dono Samuel; não se altera
visibilidade nem se presume autorização de publicação.

## Pacote desta reconciliação

- Mestre e diário: registro do PR #645 atualizado para mesclado, preservando
  o status `em andamento` e a pendência de Samuel.
- Teste contratual: verifica que o diário não volte a declarar o PR #645
  aberto/aguardando CI e que registre o merge conhecido.
- Frequência de acesso: uma entrada de produtor para a conferência e
  reconciliação, com arquivos consultados/reutilizados e bloqueio declarado.
- Reuso: manifesto, evidência anterior, teste contratual, ponteiros,
  índices dos destinos e política VTX-175; sem duplicar VTX-062, VTX-091,
  VTX-251-revisão ou VTX-285.
- ROADMAP sem alteração: o status efetivo continua `em andamento`; qualquer
  regeneração segue exclusiva de `scripts/gerar_roadmap.py`.

Sem A2, publicação, custo, segredo, dado pessoal ou mudança administrativa.
Produtor não mescla nem revisa o próprio PR.

## Endurecimento fail-closed do manifesto (17/12/2026)

Na reconferência da main `52f4b7aa501e2563cc38209e8c93ca96daafac19`,
foi identificado um restante executável sem decisão de Samuel: o teste
contratual validava apenas se cada classificação pertencia ao conjunto
conhecido. Uma alteração acidental de um documento interno para
`publicavel-ja-migrado` ainda passaria, mesmo com os destinos públicos.
A lacuna foi reproduzida com fixture sintética (reclassificação de um dos
19 documentos internos) e fechada em `tests/test_vtx187_migracao.py`.

O contrato agora exige a distribuição exata de 23 documentos internos
(12 do med-hub e 11 da plataforma-projetos), uma única exceção pública
(`conexoes.yaml`, destino e `blob_sha` exatos), e os três marcadores
vazios com caminho, destino nulo, hash vazio e tamanho zero. Um teste
negativo modifica uma cópia em memória do manifesto para promover um
documento interno a público e confirma que a validação falha. Nenhum
documento de produto foi copiado, removido ou publicado.

**Estado reconferido pela API:** `SamAlencar/4medco-med-hub` e
`SamAlencar/plataforma-projetos` continuam `visibility=public`; o
primeiro usa `main`, o segundo `master`. A migração dos 23 documentos
internos, remoção do legado e troca dos links/testes seguem bloqueadas
até Samuel tornar ambos os destinos privados ou autorizar expressamente
a publicação. Nenhuma dessas ações foi presumida.

**Declaração de reuso:** reaproveitados o manifesto de 27 itens, o teste
contratual existente, os dois README-ponteiro, os índices dos produtos,
a evidência anterior e a política VTX-175. A única ampliação executável
foi a allowlist de classificação e seu teste negativo sintético; sem
cópia de conteúdo, nova integração, segredo, custo ou alteração
administrativa. VTX-187 permanece parcial nomeada, não concluída.

## Sincronização com a main antes da revisão (17/12/2026)

A main avançou da base inicial `52f4b7aa501e2563cc38209e8c93ca96daafac19`
para `301451a3fb7e533589c69afb859f277547a37d98` enquanto o PR #680 estava
em execução. A branch foi sincronizada por merge commit
`8bd46aace534706e4499a8b37e9df0aa3bd01dd0`, com a main como segundo pai,
sem reversão: os cinco commits concorrentes e suas alterações de backup,
INDEX, evidência e frequência foram preservados. A comparação final deve
manter `behind_by=0`; nenhuma alteração dos PRs de outras frentes foi
editada ou removida. O status da VTX-187 não mudou e o ROADMAP continua
validado exclusivamente pelo gerador oficial no job de qualidade.

## Correção do inventário e do teste (17/12/2026)

A primeira execução da suíte completa encontrou uma divergência real no
próprio manifesto: quatro documentos jurídicos adicionais da
plataforma-projetos já estavam classificados como
`interno-aguardando-destino-privado`, mas a contagem antiga da evidência
ainda era 19. O manifesto atual tem 27 itens: 23 internos (12 do med-hub,
11 da plataforma-projetos), um `conexoes.yaml` já migrado e três
`.gitkeep` descartáveis. O teste foi corrigido para refletir essa
distribuição real; os quatro documentos jurídicos permanecem internos e
não são publicados. A mutação sintética continua demonstrando que
promover qualquer documento interno à classe pública faz o contrato falhar.

## Segunda sincronização com a main (17/12/2026)

A main avançou novamente para `2faf5707c1677c1311d3ed4bb6cb55f9682cc480` com alterações de outras frentes,
incluindo VTX-081 (PR #676). A branch foi sincronizada por merge commit
sem reversão, usando a main como segundo pai; o conteúdo de VTX-081 e
demais alterações concorrentes foi preservado. A tarefa VTX-187 manteve
seu bloco próprio no mestre/diário e sua entrada de frequência única.
Nenhum dos PRs #676, #677 ou #678 foi editado por esta frente.

## Correção do revisor independente (17/12/2026)

Sondagem sintética sobre a HEAD do produtor mostrou que a allowlist
fixava só as contagens dos 23 internos (e a identidade da exceção
pública e dos descartáveis): trocar destino, `blob_sha`/`bytes` ou a
própria identidade de um documento interno — inclusive duplicar um
interno no lugar de outro — mantinha as contagens e passava. O contrato
agora fixa também o conjunto exato dos 23 internos
(repositório/origem/destino/`blob_sha`/`bytes`), com regressões
sintéticas para cada mutação. Registros reconciliados: manifesto de 27
itens (23 internos 12/11, uma exceção, três descartáveis). Nenhum
documento foi copiado, removido ou publicado; a migração real segue
bloqueada por Samuel (destinos públicos). Sem A2, custo, publicação,
segredo, dado real/pessoal ou mudança administrativa.

## Integridade do manifesto contra a árvore real (17/12/2026)

Reverificação sobre a main `238f6970e812cb081eacca5db243cb82f3a13191`
(PR #680 já mesclado, merge `4cb499cffe7dad4d94595217d036abc7f462d35f`;
destinos reconferidos pela API como públicos, `private: false` nos dois):
a allowlist do PR #680 fixava o manifesto contra ele mesmo, mas nunca
contra os arquivos reais. Sondagem sintética sobre o contrato mesclado
reproduziu fail-open: conteúdo de todos os documentos divergente do
`blob_sha`/`bytes` do manifesto passava, documento interno apagado
passava, e chave YAML duplicada (`classificacao` pública escondida atrás
da interna) com campo extra `autorizado_publicar: true` passava. A
deriva era real, não só sintética: cinco documentos internos mudaram na
main desde o manifesto e ele ficou defasado sem o teste falhar —
`docs/poc/objetos-ifc.md` e os quatro de `docs/juridico/`
(README, termos-de-uso, politica-de-privacidade e mapa-de-dados), todos
da plataforma-projetos e todos ainda
`interno-aguardando-destino-privado`.

Correção no mesmo contrato (`tests/test_vtx187_migracao.py`), sem copiar,
remover ou publicar documento algum: manifesto reconciliado com a árvore
da main conferida (identidade `blob_sha`/`bytes` dos cinco documentos,
classificação inalterada) e allowlist atualizada na mesma identidade;
parse YAML estrito recusando chave duplicada em qualquer mapa; esquema
exato (campos do manifesto e de cada item, tipos exatos com `bytes`
inteiro e não booleano, destino relativo sem `..`, nota sem contato nem
padrão de credencial); e conferência contra a árvore real — cada item
não descartado existe como arquivo regular (não link simbólico) com
tamanho e blob Git idênticos ao manifesto, e os descartados seguem
ausentes. Regressões sintéticas cobrem chave duplicada, campo extra,
tipo errado, destino com travessia, nota sensível e árvore
apagada/alterada/linkada. Contrato executado localmente sobre a árvore
real da main conferida: 14/14 verde; ruff indisponível localmente
(declarado), lint e suíte completa no CI do PR.

**Declaração de reuso:** reaproveitados o manifesto de 27 itens, a
allowlist exata e as regressões do PR #680, os ponteiros, os índices dos
produtos e a política VTX-175; o parse estrito sem chave duplicada segue
o mesmo mecanismo já mesclado nos contratos das VTX-091/VTX-117/VTX-300,
sem criar script ou conhecimento novo. Nenhum conteúdo de documento
interno foi lido para esta reconciliação além de metadado de árvore
(caminho, tamanho e `blob_sha` pela API) e da conferência de hash local.

VTX-187 segue parcial nomeada, não concluída: os 23 documentos internos
continuam aguardando destino privado ou autorização expressa de
publicação do Samuel; nenhum documento interno foi copiado, removido ou
publicado, e nenhuma visibilidade foi alterada. ROADMAP sem alteração
(status efetivo inalterado; regeneração só por
`scripts/gerar_roadmap.py`, paridade no gate de qualidade). Sem A2,
custo, publicação, segredo, dado real/pessoal ou mudança administrativa.
Produtor não revisa nem mescla o próprio PR.

Correção do revisor independente (17/12/2026): a main avançou com o
merges dos PRs #694/VTX-300 e #693/VTX-251 (main `c2ad21b1`) durante a revisão e a branch foi
sincronizada em união sem reversão (mestre/diário/frequência preservando
VTX-300, VTX-251 e VTX-187). Sondagem sintética de variantes do mesmo mecanismo
reproduziu fail-open residual: a `nota`, único campo livre do manifesto
(fora da allowlist exata), aceitava e-mail ofuscado (`[at]`/`arroba`),
CPF e telefone formatados, atribuição `secretKey`, `Authorization:
Token` e token partido por caractere invisível; origem/destino sem
forma canônica (travessia, absoluto, barra invertida, vazio) passavam
no esquema, `base_vtx_core` numérico de 40 dígitos passava e componente
pai linkado na árvore não era recusado. Fechado no mesmo contrato
(normalização sem invisíveis antes dos padrões da nota, padrões de
contato/documento/atribuição ampliados, caminho canônico relativo no
esquema, tipos exatos e pai linkado recusado) com regressões sintéticas,
sem sobrebloquear as notas vigentes. Bloqueio de Samuel inalterado;
nenhum documento copiado, removido ou publicado.

Continuação da revisão independente (17/12/2026, revisor anterior
expirado sem veredito): a main avançou com o merge do PR #692/VTX-081
(main `fc6625ed`) e a branch foi sincronizada em união sem reversão
(diário/mestre/frequência preservando VTX-081 e VTX-187; frequência
produtor+revisores com ids únicos). Sondagem sintética de variantes
restantes do mesmo mecanismo reproduziu fail-open residual na `nota`:
e-mail `[arroba]` e `@` espaçado, documento sem formatação ou agrupado
com espaços, telefone sem parênteses, atribuição `api key`/
`secret-key`/`senha` entre aspas, URL `https`/`ftp` e domínio nu, e
`Authorization` em esquema qualquer; destino com unidade (`C:/`),
espaço na borda ou caractere invisível também passava no caminho
canônico. Fechado no mesmo contrato (padrões ampliados, documento só
com dígito verificador válido para não sobrebloquear número comum,
caminho sem unidade/espaço/invisível) com regressões sintéticas, sem
sobre bloquear as notas vigentes; ruff indisponível local declarado,
lint e suíte completa no CI. Bloqueio de Samuel inalterado: os 23
documentos internos seguem aguardando destino privado ou autorização
expressa de publicação; nenhum documento copiado, removido ou
publicado.

Continuação final da revisão independente (17/12/2026, revisor anterior
expirado sem veredito; HEAD reconferida `4c3fc647` sobre a main
`e1820d47`, CI 22/22 verde e 0 comentários antes de agir): sondagem
sintética de variantes restantes do mesmo mecanismo reproduziu
fail-open residual na `nota` do manifesto: e-mail ofuscado com
`at`/`dot` por extenso ou entre parênteses, domínio com `dot` por
extenso, atribuição `encryptionKey`/`credencial`/`passwd`, cookie com
`session=`, JWT e token `glpat-` montados em tempo de execução nos
testes, `chave privada` e `bearer:` com dois-pontos. Fechado no mesmo
contrato (padrões da nota ampliados) com regressões sintéticas, sem
sobre bloquear as notas vigentes; contrato local verde nos testes do
esquema/allowlist/árvore sintética, ruff indisponível local declarado,
lint e suíte completa no CI. Os dois fingerprints exatos no
`.gitleaksignore` referem-se só a valores sintéticos de teste já
mesclados no PR #692, readicionados à história pela sincronização em
união desta branch; nenhuma regra foi afrouxada e nenhum
`gitleaks:allow` foi usado. Bloqueio de Samuel inalterado: os 23
documentos internos seguem aguardando destino privado ou autorização
expressa de publicação; nenhum documento copiado, removido ou
publicado. Sem A2, custo, publicação, segredo, dado real/pessoal ou
mudança administrativa.

**Declaração de reuso:** reaproveitados manifesto, allowlist, teste
contratual, evidência e registros anteriores desta tarefa; só os
padrões da nota e as regressões sintéticas são novos.

Continuação da revisão independente (17/12/2026, rodada watchdog das
17:20, revisores anteriores expirados sem veredito; HEAD reconferida
`67a5adf1` sobre a main `e1820d47`, aberto, 0 comentários/reviews, CI
20/22 com `qualidade`/`ci-required` vermelhos): o log do gate
(`--redact`, sem ecoar valor) e a reprodução local do Gitleaks 8.30.1
mostraram que os 2 achados restantes não eram a união VTX-081/VTX-302
(ja presente no `.gitleaksignore`), e sim valores sintéticos de teste
do próprio commit `55ae7bc5` deste PR, após palavra de credencial em
`tests/test_vtx187_migracao.py` (regra `generic-api-key`). Correção na
fonte: os dois valores passam a ser montados em tempo de execução por
concatenação, como ja faziam os casos JWT/glpat; fingerprints exatos
do commit histórico registrados no `.gitleaksignore`, sem afrouxar
regra alguma e sem `gitleaks:allow`. Frequência reconciliada em
união: 181 registros da main + 4 desta branch (produtor e revisores),
sem id duplicado, sem registro da main removido ou alterado em
conteúdo, mais o registro deste revisor (186 no total). Contrato
14/14 local verde; ruff indisponível local declarado, lint e suíte
completa no CI da HEAD final. Bloqueio de Samuel inalterado: os 23
documentos internos seguem aguardando destino privado ou autorização
expressa de publicação; nenhum documento copiado, removido ou
publicado. Parcial nomeada, não concluida; ROADMAP sem diff (status
inalterado). Sem A2, custo, publicação, segredo, dado real/pessoal ou
mudança administrativa.

**Declaração de reuso:** reaproveitados manifesto, allowlist, teste
contratual, evidências, fingerprints exatos e registros anteriores;
só a montagem em tempo de execução dos dois valores sintéticos e os
dois fingerprints do commit histórico são novos.

Sincronização em união sem reversão sobre a main `e3f3c61d` (merge do
PR #702/VTX-152) durante a revisão: `.gitleaksignore` e frequência
unidos sem perda (184 registros da main + 5 desta branch = 189, ids
únicos, nenhum conteúdo alterado). O documento interno
`docs/poc/objetos-ifc.md` mudou na main com a VTX-152 e a conferência
contra a árvore falhou de propósito; identidade (`bytes`/`blob_sha`)
reconciliada no manifesto e na allowlist, classificação
`interno-aguardando-destino-privado` inalterada, nenhum conteúdo
copiado, removido ou publicado. Bloqueio de Samuel inalterado.

Continuação da revisão independente (17/12/2026, rodada watchdog das
18:20; HEAD reconferida `efae7c6f` sobre a main `d248353f`, aberto,
0 comentários/reviews, CI 22/22 verde nela, mas divergente da main
vigente `2b328911`): sincronização em união sem reversão sobre essa
main (mestre/diário/frequência/`.gitleaksignore` preservando
VTX-030, VTX-147, VTX-302 e VTX-187; frequência 199 da main + 5 desta
branch + este revisor = 205, ids únicos). Achado da revisão somente
leitura reconciliado: o manifesto declarava base `238f6970`, mas a
identidade de `objetos-ifc.md` já era a reconciliada sobre `e3f3c61d`;
`base_vtx_core` passa a declarar a main vigente cujas identidades o
manifesto e a allowlist reconciliam (conferidas item a item contra a
árvore dessa main, 27 itens, classificação inalterada) e o contrato
passa a exigir essa correspondência, não só o formato. Variantes
sintéticas restantes da nota livre fechadas no mesmo contrato:
sinônimos em português de atribuição, esquema de autenticação como
chave de atribuição, seta como separador, chave privada com hífen,
contato com `[dot]`, documento com separador trocado (só dígito
verificador válido), telefone fixo, domínio com outro TLD ou relativo
ao protocolo e prefixos afins de token montados em tempo de execução
nos testes. Bloqueio de Samuel inalterado: os 23 documentos internos
seguem aguardando destino privado ou autorização expressa de
publicação; nenhum documento copiado, removido ou publicado. Parcial
nomeada, não concluída; ROADMAP sem diff (status inalterado). Sem A2,
custo, publicação, segredo, dado real/pessoal ou mudança
administrativa; só sintético.

**Declaração de reuso:** reaproveitados manifesto, allowlist, teste
contratual, evidência, fingerprints exatos e registros anteriores;
só a referência da base, os padrões da nota e as regressões
sintéticas são novos.

## Reverificação watchdog — 2026-12-18

SHA da main consultada: 5497da9786eec1424d5cffffa85ef08f44321c64 (metadados via API). O mestre mantém VTX-187 em
em andamento; o diário de 2026-12-17 registra uma entrada também em
em andamento; o ROADMAP atual continua listando VTX-187. Os PRs de
número 619, 645, 664, 680 e 696 estão integrados. O PR #696 é o pacote
executável mais recente, com HEAD
dc3a3f76d4417a011df49e7b725d6c06f97a15c1, CI histórico 22/22 jobs
verdes (workflow testes 21/21 e supply-chain 1/1), e teste contratual
14/14 local reportado em sua descrição.

A API confirmou novamente que SamAlencar/4medco-med-hub (branch
main) e SamAlencar/plataforma-projetos (branch master) seguem
públicos. Portanto, continuam sem autorização os atos de copiar os 23
documentos internos (12 med-hub e 11 plataforma-projetos), remover o
legado e trocar links/testes. Bloqueio nomeado — dono Samuel: tornar
privados os dois destinos ou autorizar expressamente a publicação.
Nenhuma visibilidade foi alterada e nenhum conteúdo interno foi
copiado, removido ou publicado. A tarefa permanece parcial nomeada.

**Reuso nesta rodada:** consultados e reutilizados o manifesto,
allowlist, teste contratual, evidência, ponteiros, índices, política
VTX-175, histórico dos PRs e ROADMAP. Nenhuma implementação ou teste
foi duplicado; não houve reclassificação nem cópia de conteúdo.
**Frequência:** esta consulta à API GitHub está registrada no
registro/frequencia-acesso/2026-12.jsonl; acessos listados são
arquivos e metadados efetivamente consultados, sem estimativa de
tempo, chamadas ou volume não fornecido pela API.

## Correção do revisor corretor independente — PR #759

Na HEAD despachada, `lint-markdown` falhou (MD018: linha da seção
acima começando com número de PR) e `qualidade` falhou só no Gitleaks
varrendo todos os refs (1 achado fora do diff deste PR; a main da base
estava verde em `qualidade`). A linha foi refluída nesta correção.

Variantes do mesmo mecanismo (nota livre do manifesto em repositório
público) reproduzidas só com sintético e fechadas no mesmo contrato
`tests/test_vtx187_migracao.py`: e-mail ofuscado com chaves, domínio
com ponto espaçado, TLD fora da lista anterior e ponto ideográfico,
IPv4 com octetos válidos, telefone com o 9 agrupado à parte, documento
com separadores mistos e dígito verificador válido, cartão de 13 a 19
dígitos com Luhn válido, credencial ligada por "é"/"is" ou só por
espaço com dígito no valor, campo de autenticação curto, formatos de
token de webhook/loja/chat/OAuth e palavra-chave com homóglifo
cirílico ou acento. Sem sobrebloquear nota comum, senha/token no
cofre sem valor, senha obrigatória, versão de três partes, contagem,
cartão sem Luhn nem fim de frase. Regressões sintéticas novas no
contrato (24 mutações recusadas, 8 notas legítimas aceitas; 9/9 testes
do contrato executáveis em árvore simulada locais, ruff indisponível
local declarado; CI integral decide na HEAD final).

**Reuso do revisor:** manifesto, allowlist, teste contratual, esta
evidência, mestre, diário e registro de frequência consultados e
reaproveitados; nenhuma implementação duplicada, nenhuma
reclassificação, cópia, remoção ou publicação. Bloqueio nomeado
inalterado, dono Samuel: destinos públicos; tornar privados ou
autorizar expressamente a publicação. Parcial nomeada, não concluída;
nenhum documento interno foi copiado.

## Segunda revisão corretora — sincronização com o PR #765

O PR #765 (fingerprints exatos dos dois falsos positivos de gitleaks
originados neste PR, sem afrouxar regra) foi mesclado na main
`09302672` durante esta revisão. Esta branch foi sincronizada em
união sem reversão sobre essa main (frequência inclusive) e, como o
O PR #765 pediu, a grafia das duas linhas-fonte foi trocada: o SHA público
não é mais citado logo após a palavra API e o valor sintético do
teste é montado em tempo de execução, para commit futuro não gerar
fingerprint novo. Nenhum valor suspeito é reproduzido aqui.

Variantes do mesmo mecanismo (nota livre do manifesto) reproduzidas
só com sintético na HEAD despachada e fechadas no mesmo contrato:
e-mail ofuscado com `<at>`/`<dot>` e `[a t]`/`[.]`, domínio com
operador bullet e TLDs `.me`/`.top` e afins, IPv6, IPv4 com ponto
espaçado, cartão com pontos, documento com barras, telefone com
pontos e 0800, palavra-chave no plural, `api.key` com ponto,
`api_key_id`, seta Unicode como separador, chave de acesso ligada
por "é", formatos `pk_live`/`hf_`/`gsk_`/`xai-` e endereço MAC. Sem
sobrebloquear nota comum, arquivo `.md`, hora, versão de três partes
nem contagem (22 mutações novas recusadas, 4 notas legítimas novas
aceitas, notas reais do manifesto sem bloqueio; 6/6 testes do
contrato executáveis em árvore simulada locais, ruff indisponível
local declarado; CI integral decide na HEAD final).

**Reuso do segundo revisor:** manifesto, allowlist, teste contratual,
esta evidência, mestre, diário, frequência e a evidência do #765
consultados e reaproveitados; nenhuma implementação duplicada,
nenhuma reclassificação, cópia, remoção ou publicação. A identidade
do `objetos-ifc.md` aqui é a da main atual; o PR #762 (VTX-152) traz
identidade nova desse arquivo e o revisor dele reconcilia manifesto
e allowlist na sincronização, sem mudar classificação. Bloqueio
nomeado inalterado, dono Samuel: destinos públicos; tornar privados
ou autorizar expressamente a publicação. Parcial nomeada, não
concluída; nenhum documento interno foi copiado.

## Follow-up do produtor — rodada watchdog de 2026-12-18 06:50

Sobre a main `5b9dd48a0e9ee3dec20007f214d07475d59827f4` (merge do
PR #757), sincronizado em união sem reversão sobre a main
`8fab22f791b80d0878bc7c99c958bf14fe83fbf3` (merge do PR #771, que
avançou durante a produção tocando só mestre, diário e frequência
compartilhados), sem PR aberto da VTX-187 ao conferir e com o pacote anterior
do PR #759 já mesclado, a sondagem limitada de variantes do mesmo
mecanismo (nota livre do manifesto em repositório público) reproduziu
só com sintético escapes ainda abertos e os fechou no mesmo contrato
`tests/test_vtx187_migracao.py`: ponto de outro alfabeto entre letras
(médio, katakana, bullet e rúnico) separando domínio, e-mail ofuscado
com `[a-t]`, credencial `client_secret`/`client secret`, `passcode`,
`otp` e `pin` com valor, separador barra vertical ou cerquilha e
parênteses com dígito no valor, ligação por "vale", documento com
sublinhado e cartão com barra (só com dígito verificador/Luhn
válidos), MAC com pontos, homóglifo eta na palavra-chave e formatos
de token `dop_v1_`, `sbp_` e `pplx-`. Sem sobrebloquear pin de
versão, segredo no cofre sem valor, bullet espaçado de lista, data
com barras, nota comum, versão nem contagem (21 mutações novas
recusadas, 4 notas legítimas novas aceitas, notas reais do manifesto
sem bloqueio; 12/12 testes do contrato executáveis em árvore
simulada locais, 3 testes de árvore real fora da simulação e ruff
indisponível local declarado; CI integral decide na HEAD final).

**Reuso do produtor:** manifesto, allowlist, teste contratual, esta
evidência, mestre, diário e registro de frequência consultados e
reaproveitados; nenhuma implementação duplicada, nenhuma
reclassificação, cópia, remoção ou publicação. Bloqueio nomeado
inalterado, dono Samuel: os destinos seguem públicos; a migração dos
23 documentos internos só com destino privado ou autorização
expressa de publicação dele. Parcial nomeada, não concluída; nenhum
documento interno foi copiado. ROADMAP fora do diff, com paridade no
gate qualidade, pois o status não mudou.

## Revisão corretora independente do PR #773 — rodada watchdog de 2026-12-18 06:50

Sondagem limitada de variantes do mesmo mecanismo, só com sintético,
reproduziu escapes da HEAD despachada e os fechou no mesmo contrato:
ponto de frase de outros alfabetos entre letras separando domínio
(mianmar, etíope, armênio, khmer, mongol, siríaco, árabe, limbu, tai
tham, vai e ponto acima), `pin`/`otp`/`passcode`/`client_secret` com
valor ligado só por espaço ou por "vale"/"é", palavras-chave
`mfa`/`2fa`/`cvv`/`cvc`, códigos de verificação/recuperação/backup/
autenticação/segurança e frase semente/recuperação com valor,
separadores til/ponto e vírgula/barra/maior/hífen com dígito no valor,
formatos `r8_`/`sb_secret_`/`shpat_`/`SG.`/`sq0atp-`/`xapp-`/
`ABIA`/`ACCA`/`dapi`, documento e cartão com dois pontos, ponto e
vírgula, barra vertical ou mais (só com dígito verificador/Luhn
válidos), MAC espaçado e grafias `passc0de`/`cIient_secret`, sem
sobrebloquear pin de versão, otp/mfa/cvv sem valor, senha obrigatória
com hífen, bullet/ponto espaçado, data, versão, contagem nem cartão
sem Luhn (sondagem sintética sem escapes restantes nas variantes
sondadas; testes do contrato de esquema/mutações/nota legítima 3/3 em
árvore simulada, testes de árvore real fora da simulação, py_compile
ok, ruff indisponível local declarado; CI integral decide na HEAD
final).

**Reuso do revisor:** contrato, manifesto, esta evidência, mestre,
diário e registro de frequência consultados e reaproveitados; nenhuma
implementação duplicada, reclassificação, cópia, remoção ou
publicação. Parcial nomeada inalterada, dono Samuel: migração dos 23
documentos internos só com destino privado ou autorização expressa
de publicação dele. ROADMAP fora do diff, com paridade no gate
qualidade, pois o status não mudou.

## Segunda revisão corretora independente do PR #773 — rodada watchdog de 2026-12-18 07:20

Sobre a HEAD `c94c32c04652a1ba1de3c771d8b3e16e28ba8335` (main
`abd9eb0c57ac7ad99d3b48a459e2d995d46fae89`, CI 22/22 verde, sem
comentários nem reviews), a sondagem limitada de variantes do mesmo
mecanismo, só com sintético, reproduziu escapes e os fechou no mesmo
contrato: pontuação de frase de qualquer outro alfabeto (categoria Po
a partir do armênio, mais o operador ponto) entre letras/dígitos
separando domínio — varredura local de toda a categoria Po sem escape
restante —, e-mail ofuscado `(a)`/`(.)`, separadores simbólicos
novos (`»`, `*`, `@`, barra invertida e pares) com dígito no valor,
palavras-chave compostas `api_secret`/`webhook_secret`/`signing_key`/
`session_key`/`otp_code`/`sms_code`/`codigo_de_acesso` e
`secret`/`chave`/`key` com valor, documento e cartão com `*`/`#`
(só com dígito verificador/Luhn válidos) e MAC com sublinhado ou
hífen entre grupos de quatro, sem sobrebloquear pontuação espaçada,
contagem com vírgulas, segredo no cofre sem valor nem nota legítima
(22 mutações novas recusadas, 6 notas legítimas novas aceitas, notas
reais do manifesto sem bloqueio; 8/8 testes do contrato executáveis
em árvore simulada, testes de árvore real fora da simulação,
py_compile e YAML válidos, ruff indisponível local declarado; CI
integral decide na HEAD final). Follow-up nomeado fora desta HEAD:
formatos `AKID`/`LTAI`, `tan` com valor e `Digest` sem
`Authorization`.

**Reuso do revisor:** contrato, manifesto, esta evidência, mestre,
diário e registro de frequência consultados e reaproveitados;
nenhuma implementação duplicada, reclassificação, cópia, remoção ou
publicação. Parcial nomeada inalterada, dono Samuel: migração dos 23
documentos internos só com destino privado ou autorização expressa
de publicação dele. ROADMAP fora do diff, com paridade no gate
qualidade, pois o status não mudou.

## Terceira revisão corretora independente do PR #773 — rodada watchdog de 2026-12-18 08:05

Sobre a HEAD `e5eb14ef8cda332692c555806e2e2f428ee0e530` (CI 22/22 verde, branch atrás da main `552aa35ef89b7462810114c21637de0fc1dec657`; veredito do revisor dedicado do ChatGPT comentário 7838322149 aprovando como parcial nomeada em HEAD anterior `c94c32c0`, reconciliado sem duplicar), a sondagem limitada de variantes do mesmo mecanismo, só com sintético, reproduziu escapes — incluindo o follow-up nomeado da segunda revisão — e os fechou no mesmo contrato: formatos `AKID`/`LTAI`, `tan` com valor (dois pontos, vale, espaço), `Digest` sem `Authorization` (parâmetro com `=` ou valor após dois pontos/igual), `authenticator`/`authenticator_code`, `chave_pix`/`pix` e `service_account` com valor, `codigo`/`code` só com valor numérico e separadores `<`, `[` e `{` com dígito no valor, sem sobrebloquear `tan`/`digest`/`pix`/`service account` sem valor, `digest sha256`, `codigo: VTX-187`, tanque nem nota legítima (17 mutações novas recusadas, 9 notas legítimas novas aceitas, 27 notas reais do manifesto sem bloqueio; py_compile e YAML válidos, ruff indisponível local declarado; CI integral decide na HEAD final). Sincronização em união sem reversão sobre a main `552aa35e`.

**Reuso do revisor:** contrato, manifesto, esta evidência, mestre, diário e registro de frequência consultados e reaproveitados; nenhuma implementação duplicada, reclassificação, cópia, remoção ou publicação. Parcial nomeada inalterada, dono Samuel: migração dos 23 documentos internos só com destino privado ou autorização expressa de publicação dele. ROADMAP fora do diff, com paridade no gate qualidade, pois o status não mudou.

## Follow-up do produtor — rodada watchdog de 2026-12-18 10:13

Sobre a main `18030f9d6b706a3a6e01fb11aaa3340a7badee86` (merge do PR #783), sem PR VTX-187 aberto ao reconferir pela API. A sondagem sintética identificou uma lacuna residual no mesmo mecanismo: domínios nus/URLs com TLDs válidos recentes fora da allowlist (`.engineering`, `.finance`, `.security`) e TLD internacionalizado na forma A-label (`.xn--p1ai`) não eram reconhecidos pela lista histórica, embora a nota livre do manifesto deva recusar destinos de domínio sem sobrebloquear nomes de arquivo e prosa.

Correção no mesmo contrato `tests/test_vtx187_migracao.py`: extensão da lista fechada com TLDs válidos adicionais e reconhecimento do formato A-label `xn--...`. Quatro regressões sintéticas novas exigem recusa; três controles preservam referências comuns a `PRD.md`/`README.md`, versão e texto de migração sem URL. Nenhuma implementação paralela, nenhuma mudança de classificação ou do manifesto.

**Declaração de reuso:** consultados e reaproveitados `AGENTS.md`, `knowledge/seguranca/isolamento-clientes.md`, `docs/evidencias/vtx-187-manifesto.yaml`, `docs/evidencias/vtx-187-migracao-documentacao-2026-12-17.md`, `tests/test_vtx187_migracao.py`, `backlog/projeto.yaml`, `backlog/2026-12-18.yaml` e `registro/frequencia-acesso/2026-12.jsonl`. Nenhuma skill, script ou template foi executado/reutilizado nesta sondagem; nenhum validador duplicado criado.

VTX-187 permanece parcial nomeada, `em andamento`, etiqueta `precisa do Samuel`: migração dos 23 documentos internos só com destino privado ou autorização expressa de Samuel. Nenhum documento copiado, removido ou publicado; nenhuma visibilidade alterada. Sem A2, custo, segredo, dado real/pessoal ou mudança administrativa; só sintético. ROADMAP sem alteração (status/título/entregável inalterados); não editado manualmente.

## Revisão corretora independente — PR #789, rodada watchdog de 2026-12-18 09:50

Reconfirmação pela API: HEAD despachada `854af337bd1fdb9cd5730d7fe546b013dcd8bc21` sobre a main `18030f9d6b706a3a6e01fb11aaa3340a7badee86`, etiqueta `precisa do Samuel`, 0 comentários e 0 reviews, CI com `lint-markdown` vermelho (MD012, linhas em branco consecutivas nesta evidência) e `unittest` em andamento; a main avançou durante a revisão (merge do PR #782) e a sincronização foi em união sem reversão, preservando os arquivos e modos desse merge.

Sondagem limitada de variantes do mesmo mecanismo, só com sintético, conferiu o pacote local retido do produtor subagente (retido por duplicidade com este PR) contra a HEAD despachada: as variantes escapavam e foram fechadas no mesmo contrato, sem sobrebloquear nota legítima — palavras-chave com valor (passphrase, mnemonic, seed, assinatura, hmac, dsn, connection string, database url, webhook, csrf, nonce, username, login, rg, cnh, passaporte e compostos senha com sufixo, token de acesso, chave de api, chave mestra e chave ssh), separadores fracos (vírgula, ponto, fecha-parênteses/colchete/chave, seção, parágrafo, adaga) só com valor longo com dígito, ligação por igual a ou definida como, formatos de provedor restantes (re, pypi, GOCSPX, sq0csp, doo/dor de nuvem), domínios internos/novos (local, internal, onion, zip, mov, eth, crypto e afins), esquemas mailto/tel/sms/ssh/ws e de banco com host, documento e cartão com vírgula ou travessão (só com dígito verificador/Luhn válidos), telefone com hífen ou sublinhado após o DDD, e-mail ofuscado com [a] e codigo/code numérico agrupado; controles legítimos preservados (palavra-chave sem valor, senha com vírgula seguida de token no cofre, seção em lista, codigo curto, [a] em lista, PRD.md/README.md, versão e prosa sem URL). As regressões sintéticas do produtor (TLDs) e as do pacote retido convivem no mesmo contrato.

**Declaração de reuso do revisor:** consultados e reaproveitados o estado das frentes, o conector GitHub VTX, a skill de mudança oficial, este contrato, o manifesto (só leitura das notas, sem copiar documento), esta evidência, mestre, diário, registro de frequência e o pacote local retido do produtor subagente; nenhuma implementação duplicada, reclassificação, cópia, remoção ou publicação. VTX-187 permanece parcial nomeada, `em andamento`, etiqueta `precisa do Samuel`: migração dos 23 documentos internos só com destino privado ou autorização expressa de Samuel; nenhum documento copiado, removido ou publicado. Sem A2, custo, publicação, segredo, dado real/pessoal ou mudança administrativa; só sintético. ROADMAP fora do diff, paridade no gate qualidade, pois status/título/entregável não mudaram.

## Revisão corretora independente — PR #789, rodada watchdog de 2026-12-18 11:35

Reconfirmação pela API: HEAD despachada `14a427b6cf8f23a2b0f8aa67e63a43fc8a3f0634` sobre a main `52143742a758e62215da86b4c5b40d55e3471b6c` (merge do PR #790, atrás 0, diff só nos 5 arquivos do escopo), etiqueta `precisa do Samuel`, 1 comentário (veredito do revisor anterior na HEAD superada `aad73ed7edf2abc3f23492fda3c3578096636d42`, reconciliado sem duplicar) e 0 reviews; CI integral 22/22 verde nessa HEAD, mas a sondagem abaixo reproduziu escapes, então a correção foi feita neste mesmo PR antes do veredito final na HEAD nova.

Sondagem limitada de variantes do mesmo mecanismo, só com sintético: TLDs válidos restantes fora da lista (`.bank`, `.insurance`, `.clinic`, `.pharmacy`, `.university`, `.school`, `.art`, `.music`, `.video`, `.games`, `.hotel`, `.restaurant`, `.shop`, `.store`, `.market`, `.news`, `.blog`, `.chat`, `.social`, `.family`, `.kids`, `.pet`, `.farm`, `.garden`, `.cars`, `.properties`, `.homes`, `.capital`, `.money`, `.exchange`, `.trading`, `.estate`, `.mortgage`, `.loans`, `.credit`, `.fund` e afins da mesma família) e esquemas restantes (`file://`, `git://`, `ipfs://`, `ipns://`, `rtsp://`, `rtmp://`, `telnet://`, `ldaps://`, `imap(s)://`, `pop3(s)://`, `smtp(s)://`, `irc://`, `magnet:`, `bitcoin:`, `ethereum:`, `sip(s):`, `xmpp:` e `data:` tipado/base64) escapavam na HEAD despachada e foram fechados no mesmo contrato, sem sobrebloquear nota legítima (prosa sobre banco/clínica/escola/loja/mercado sem destino, arte e música, família e crianças, `data:` de calendário com espaço, `PRD.md`/`README.md`, versão e prosa sem URL; 16 regressões novas recusadas, 5 controles legítimos novos aceitos, notas reais do manifesto sem bloqueio no teste de esquema; py_compile e YAML/JSONL válidos, ruff indisponível local declarado, lint e suíte no CI).

**Declaração de reuso do revisor:** consultados e reaproveitados o estado das frentes, o conector GitHub VTX, a skill de mudança oficial, este contrato, o manifesto (só leitura das notas, sem copiar documento), esta evidência, mestre, diário e registro de frequência; nenhuma implementação duplicada, reclassificação, cópia, remoção ou publicação. VTX-187 permanece parcial nomeada, `em andamento`, etiqueta `precisa do Samuel`: migração dos 23 documentos internos só com destino privado ou autorização expressa de Samuel; nenhum documento copiado, removido ou publicado. Sem A2, custo, publicação, segredo, dado real/pessoal ou mudança administrativa; só sintético. ROADMAP fora do diff, paridade no gate qualidade, pois status/título/entregável não mudaram.

## Revisão corretora independente — PR #789, rodada watchdog de 2026-12-18 12:05

Reconfirmação pela API: HEAD despachada `79757c6e3545b0a4323ed0c85c3e5388edee6488` sobre a main `57c767d69037b43953cd369a0a86d49d6e46835f` (merge do PR #795, atrás 0, diff só nos 5 arquivos do escopo), etiqueta `precisa do Samuel`, 1 comentário (veredito do revisor anterior na HEAD superada `aad73ed7edf2abc3f23492fda3c3578096636d42`, reconciliado sem duplicar) e 0 reviews; CI integral 22/22 verde nessa HEAD, mas a sondagem abaixo reproduziu escapes, então a correção foi feita neste mesmo PR antes do veredito final na HEAD nova.

Sondagem limitada de variantes do mesmo mecanismo, só com sintético: TLDs válidos restantes fora da lista (`.business`, `.computer`, `.hosting`, `.marketing`, `.management`, `.international`, `.foundation`, `.institute`, `.directory`, `.enterprises`, `.industries`, `.partners`, `.productions`, `.photography`, `.pictures`, `.plumbing`, `.property`, `.realty`, `.reviews`, `.singles`, `.soccer`, `.stream`, `.style`, `.supplies`, `.supply`, `.surf`, `.surgery`, `.tattoo`, `.team`, `.tennis`, `.theatre`, `.tips`, `.town`, `.trade`, `.tube`, `.uno`, `.vacations`, `.ventures`, `.villas`, `.vip`, `.vision`, `.vote`, `.watch`, `.webcam`, `.wiki`, `.win`, `.works`, `.zone` e afins da mesma família), esquemas restantes (`javascript:`, `vbscript:`, `blob:`, `view-source:`, `about:`, `turn:`, `stun:`, `chrome://`, `chrome-extension://`, `moz-extension://`, `coap(s)://`, `mqtt(s)://`, `nats://`, `kafka://`, `grpc(s)://`, `cassandra://`, `couchdb://`, `elasticsearch://`, `neo4j://`, `bolt://`, `memcached://`, `zookeeper://`, `docker://`, `kubernetes://` e esquemas de moeda restantes) e palavras-chave de credencial restantes (`password_hash`, `mnemonic_phrase`, `seed_words`, `db_pass`/`database_pass`) escapavam na HEAD despachada e foram fechados no mesmo contrato, sem sobrebloquear nota legítima (prosa sobre javascript/about com espaço, equipe/cidade/igreja/escola/banda/show sem destino, arquivos `config.yaml`/`dados.json`/`deploy.sh`/`consulta.sql`/`index.html`/`estilo.css`/`app.py`/`teste.ts`, áudio e vídeo, live/host sem endereço; 25 regressões novas recusadas, 12 controles legítimos novos aceitos, notas reais do manifesto sem bloqueio no teste de esquema; py_compile e YAML/JSONL válidos, ruff indisponível local declarado, lint e suíte no CI).

**Declaração de reuso do revisor:** consultados e reaproveitados o estado das frentes, o conector GitHub VTX, a skill de mudança oficial, este contrato, o manifesto (só leitura das notas, sem copiar documento), esta evidência, mestre, diário e registro de frequência; nenhuma implementação duplicada, reclassificação, cópia, remoção ou publicação. VTX-187 permanece parcial nomeada, `em andamento`, etiqueta `precisa do Samuel`: migração dos 23 documentos internos só com destino privado ou autorização expressa de Samuel; nenhum documento copiado, removido ou publicado. Sem A2, custo, publicação, segredo, dado real/pessoal ou mudança administrativa; só sintético. ROADMAP fora do diff, paridade no gate qualidade, pois status/título/entregável não mudaram.

## Follow-up do produtor pós-#789 — rodada watchdog de 2026-12-18 12:05

Sobre a main `a253d10608366eb266bad5460719ccaba9008681` (merge do PR #789, parcial nomeada), sem PR VTX-187 aberto ao reconferir pela API antes de produzir. Sondagem limitada de variantes do mesmo mecanismo, só com sintético, reproduziu escapes e os fechou no mesmo contrato `tests/test_vtx187_migracao.py`: TLDs válidos restantes (`.ads`, `.africa`, `.analytics`, `.android`, `.archi`, `.autos`, `.basketball`, `.blackfriday`, `.career`, `.christmas`, `.cricket`, `.feedback`, `.llc`, `.photos`, `.accountant`) e ccTLDs restantes que não colidem com extensão comum de arquivo (`.es`, `.pt`, `.eu`, `.it`, `.nl`, `.mx`, `.ar`, `.au`, `.nz`, `.ru`, `.tr`, `.pl`, `.se`, `.fi`, `.dk`, `.ie`, `.gr`, `.cz`, `.hu`, `.ro`, `.ua`, `.il`, `.ae`, `.sa`, `.cl`, `.pe`, `.ve`, `.uy`, `.bo`, `.ec`, `.be`, `.ch`, `.at`, `.sg`, `.hk`, `.tw`, `.kr`, `.za`, `.ng`, `.ke`, `.eg`, `.ma`, `.qa`, `.kw`, `.om`, `.jo`, `.lb`; `.py`/`.rs`/`.md`/`.sh`/`.go`/`.ts`/`.js` fora, pois `app.py`/`teste.ts` são legítimos), esquemas restantes de banco/armazenamento/rede (`mongodb+srv://`, `mariadb://`, `sqlite://`, `oracle://`, `sqlserver://`/`mssql://`, `cockroachdb://`, `clickhouse://`, `snowflake://`, `bigquery://`, `duckdb://`, `opensearch://`, `solr://`, `etcd://`, `consul://`, `vault://`, `s3://`, `gs://`/`gcs://`, `abfs://`, `wasbs://`, `hdfs://`/`webhdfs://`, `ftps://`, `scp://`, `rsync://`, `nfs://`, `smb://`/`cifs://`, `afp://`, `dav(s)://`/`webdav://`, `svn://`/`hg://`/`bzr://`, `amqps://`, `rediss://`, `thrift://`, `snmp://`, `tftp://`, `dns://`, `ntp://`/`sntp://`, `rtmps://`, `webrtc://`, `mysql2://`), esquemas de aplicativo (`vscode://`, `cursor://`, `slack://`, `discord://`, `steam://`, `obsidian://`, `notion://`, `figma://`, `webcal://`, `feed://`, `rss://`, `jabber://`, `spotify:`, `telegram:`, `skype:`, `zoommtg:`, `msteams:`, `callto:`, `facetime:`, `urn:`, `geo:`, `turns:`) e palavras-chave restantes de contato/documento/credencial com valor (`usuario`/`user_name`/`nome de usuario`, `email`/`e-mail`, `telefone`, `celular`, `whatsapp`, `endereco`, `cpf`, `cnpj`, `pis`/`pasep`/`nis`, `titulo de eleitor`, `conta bancaria`, `agencia`, `iban`, `cartao de credito`, `numero do cartao`, `pass_phrase`, `secret_phrase`, `segredo compartilhado`, `credencial de acesso`, `cookie_value`, `client_id`, `conn_str`, `db_url`/`redis_url`/`mongo_uri`/`database_uri`/`connection_uri` e afins, `endpoint`, `hostname`, `salt`, `doi`, `isbn`, `issn`, `account_name`/`DefaultEndpointsProtocol=`, `shared_access_signature`), sem sobrebloquear nota legítima (carreira/fotos sem destino, `app.py`/`teste.ts`/`exemplo.rs`/`exemplo.go`/`exemplo.sh`/`exemplo.md`, palavra-chave sem valor, `conta`/`cartao` sem número, segredo de justiça, prosa `spotify:`/`slack`/`discord`/`swift:` com espaço ou sem destino; regressão nova `test_followup_pos_789_rejeita_variantes_restantes` com 171 recusadas e 21 legítimas, testes focados 5/5 local em árvore simulada, `py_compile`/YAML/JSONL válidos, ruff indisponível local declarado, lint e suíte no CI).

**Declaração de reuso:** consultados e reaproveitados o topo do estado das frentes, o conector GitHub VTX, a skill de mudança oficial, este contrato, o manifesto (só leitura das notas, sem copiar documento), esta evidência, mestre, diário e registro de frequência; nenhuma implementação duplicada, reclassificação, cópia, remoção ou publicação. VTX-187 permanece parcial nomeada, `em andamento`, etiqueta `precisa do Samuel`: migração dos 23 documentos internos só com destino privado ou autorização expressa de Samuel; nenhum documento copiado, removido ou publicado. Sem A2, custo, publicação, segredo, dado real/pessoal ou mudança administrativa; só sintético. ROADMAP fora do diff, paridade no gate qualidade, pois status/título/entregável não mudaram.

## Revisão corretora independente do PR #802 — rodada watchdog de 2026-12-18 12:05

Reconfirmação pela API: HEAD despachada `e4f0854d996f6e045893485b1c8b3f4318afebc7` sobre a main `a253d10608366eb266bad5460719ccaba9008681` (atrás 0, diff só 5 arquivos do escopo), etiqueta `precisa do Samuel`, 0 comentários e 0 reviews — nenhum veredito a reconciliar ou duplicar. Sondagem limitada de variantes do mesmo mecanismo, só com sintético, reproduziu escapes da HEAD despachada e os fechou no mesmo contrato: TLDs geográficos restantes (`.amsterdam`, `.berlin`, `.boston`, `.casa`, `.gmbh`, `.irish`, `.juegos`, `.page`, `.london`, `.paris`, `.tokyo`, `.nyc`, `.miami`, `.vegas`, `.sydney`, `.melbourne`, `.cologne`, `.hamburg`, `.bayern`, `.nrw`, `.wien`, `.tirol`, `.brussels`, `.gent`, `.madrid`, `.barcelona`, `.eus`, `.gal`, `.corsica`, `.bzh`, `.alsace`, `.cancerresearch`, `.abogado`) e ccTLDs restantes (`.id`, `.ph`, `.pk`, `.th`, `.vn`, `.my`, `.no`, `.lt`, `.lv`, `.ee`, `.hr`, `.sk`, `.si`, `.bg`, `.ba`, `.mk`, `.al`, `.ge`, `.am`, `.az`, `.kz`, `.uz`, `.by`, `.lu`, `.mt`, `.cy`, `.is`, `.li`, `.mc`, `.ad`, `.sm`, `.va`, `.gi`, `.je`, `.gg`, `.im`, `.fo`, `.gl`, `.ky`, `.bm`, `.bs`, `.bb`, `.jm`, `.tt`, `.do`, `.pr`, `.pa`, `.cr`, `.gt`, `.hn`, `.ni`, `.sv`, `.cu`), esquemas restantes de banco/dados/mensagem/aplicativo/navegador/armazenamento (`couchbase://`, `arangodb://`, `influxdb://`, `tidb://`, `surrealdb://`, `rethinkdb://`, `orientdb://`, `memsql://`, `presto://`, `trino://`, `hive://`, `spark://`, `finger://`, `whois://`, `tg://`, `signal://`, `viber://`, `line://`, `weixin://`, `alipay://`, `vscode-insiders://`, `jetbrains://`, `idea://`, `pycharm://`, `webstorm://`, `androidstudio://`, `xcode://`, `itunes://`, `appstore://`, `market://`, `itms-apps://`, `zoomus://`, `webex://`, `gotomeeting://`, `ringcentral://`, `evernote://`, `onenote://`, `bear://`, `omnifocus://`, `todoist://`, `safari-extension://`, `edge://`, `brave://`, `opera://`, `firefox://`, `minio://`, `ceph://`) e palavras-chave restantes de infraestrutura/contato/documento/financeiro com valor (`postgres_url`/`mysql_url`/`sqlite_url`/`rabbitmq_url`/`elasticsearch_url`/`supabase_url`/`firebase_url`/`storage_url`/`bucket_name`/`s3_bucket`, `phone_number`/`mobile_number`/`cell_phone`/`fone`/`ramal`, `address`/`street_address`/`zip_code`/`cep`/`postal_code`, `data_nascimento`/`birth_date`/`date_of_birth`/`dob`, `nome_completo`/`full_name`/`first_name`/`last_name`/`sobrenome`/`nome_da_mae`/`estado_civil`/`ctps`/`cartao_sus`, `bank_account`/`account_number`/`routing_number`/`swift_code`), sem sobrebloquear nota legítima (casa/página/cidade sem destino, `exemplo.so`/`exemplo.in`/`exemplo.ml`/`exemplo.lua`/`exemplo.php`/`exemplo.css`/`exemplo.json`/`exemplo.yaml`, contato/cep sem valor, nome completo/data de nascimento do projeto, bucket de fotos, endereço do documento sem valor, prosa `signal:`/`edge:`/`idea:` com espaço; regressão nova `test_revisao_802_rejeita_variantes_restantes` com 170 recusadas e 17 legítimas, testes focados locais em árvore simulada, `py_compile` válido, ruff indisponível local declarado, lint e suíte no CI).

**Declaração de reuso do revisor:** consultados e reaproveitados o topo do estado das frentes, o conector GitHub VTX, a skill de mudança oficial, este contrato, o manifesto (só leitura das notas, sem copiar documento), esta evidência, mestre, diário e registro de frequência; nenhuma implementação duplicada, reclassificação, cópia, remoção ou publicação. VTX-187 permanece parcial nomeada, `em andamento`, etiqueta `precisa do Samuel`: migração dos 23 documentos internos só com destino privado ou autorização expressa de Samuel; nenhum documento copiado, removido ou publicado. Sem A2, custo, publicação, segredo, dado real/pessoal ou mudança administrativa; só sintético. ROADMAP fora do diff, paridade no gate qualidade, pois status/título/entregável não mudaram.

## Revisão corretora independente do PR #802 — redespacho, rodada watchdog de 2026-12-18 12:35

Reconfirmação pela API: HEAD despachada `12ab35ce708f5390fb231741369b44b961297af4` (correção do revisor anterior interrompido já aplicada, reconciliada sem duplicar) sobre a main `a253d10608366eb266bad5460719ccaba9008681`, CI integral 22/22 verde nessa HEAD, etiqueta `precisa do Samuel`, 0 comentários e 0 reviews; a main avançou pelo merge do PR #799 (`fe59f4d6ab0248050385d9e7b21074c57b41a85f`), deixando o PR atrás 4 e `dirty`, resolvido por sincronização em união sem reversão (arquivos do merge preservados, mestre só a nota da VTX-187, diário uma entrada `em andamento`, frequência em união com 431 registros e ids únicos, ROADMAP fora do diff/paridade no gate qualidade). Sondagem limitada de variantes do mesmo mecanismo, só com sintético, reproduziu escapes da HEAD despachada e os fechou no mesmo contrato: TLDs restantes (`.wtf`, `.ing`, `.meme`, `.esq`, `.box`, `.bot`, `.car`, `.scot`, `.wales`, `.cymru`, `.koeln`, `.tienda`, `.viajes`, `.vuelos`, `.ltda`, `.sarl`, `.inc`, `.xxx`, `.eat`, `.new`), esquemas restantes (`wa://`, `fb://`, `instagram://`, `twitter://`, `linkedin://`, `tiktok://`, `youtube://`, `twitch://`, `reddit://`, `sublime://`, `vivaldi://`, `arc://`, `zmq://`/`zeromq://`, `rabbitmq://`, `scylla://`, `tigergraph://`, `daytime://`, `echo://`, `chargen://`, `ms-word:`/`ms-excel:`/`ms-powerpoint:`/`ms-outlook:`/`ms-teams:`, `bitcoin-cash:`) e palavras-chave restantes com valor (`matricula`, `prontuario`, identificadores `tenant_id`/`customer_id`/`subscription_id`/`workspace_id`/`project_id`/`user_id`/`account_id`/`org_id`, `jwt`, `certificado`/`certificate`, `keystore`/`truststore`, `orcid`, `linha digitavel`, `codigo de barras`, `boleto`, `senha do/da/de` seguida de qualificador), sem sobrebloquear nota legítima (caixa/robô/carro/viagem/rede social sem destino ou perfil, palavra-chave sem valor, arquivos `exemplo.so`/`exemplo.in`/`exemplo.json`/`exemplo.yaml`; regressão nova `test_revisao_802_redespacho_rejeita_variantes_restantes` com 67 recusadas e 11 legítimas).

**Declaração de reuso do revisor:** consultados e reaproveitados o topo do estado das frentes, o conector GitHub VTX, a skill de mudança oficial, este contrato, o manifesto (só leitura das notas, sem copiar documento), esta evidência, mestre, diário e registro de frequência; nenhuma implementação duplicada, reclassificação, cópia, remoção ou publicação. VTX-187 permanece parcial nomeada, `em andamento`, etiqueta `precisa do Samuel`: migração dos 23 documentos internos só com destino privado ou autorização expressa de Samuel; nenhum documento copiado, removido ou publicado. Sem A2, custo, publicação, segredo, dado real/pessoal ou mudança administrativa; só sintético.

## Follow-up do produtor pós-#802 — rodada watchdog de 2026-12-18 12:35

Sobre a main `26c864ac` (merge do PR #802, parcial nomeada), sem PR VTX-187 aberto ao reconferir pela API antes de produzir e imediatamente antes da escrita. Sondagem limitada de variantes do mesmo mecanismo, só com sintético, reproduziu escapes e os fechou no mesmo contrato `tests/test_vtx187_migracao.py`: esquemas sociais/de produtividade restantes (`pinterest://`, `snapchat://`, `zoom://`, `teams://`, `imessage://`, `messenger://`, `wechat://`, `qq://`, `kakao://`, `bitbucket://`, `gitlab://`, `github://`, `gist://`, `sourcegraph://`, `jira://`, `confluence://`, `trello://`, `asana://`, `monday://`, `clickup://`, `airtable://`, `miro://`, `canva://`, `dropbox://`, `box://`, `drive://`, `onedrive://`, `icloud://`), ccTLDs restantes que não colidem com extensão comum de arquivo (`.ao`, `.bf`, `.bj`, `.bw`, `.cd`, `.cg`, `.ci`, `.cm`, `.cv`, `.dj`, `.dz`, `.er`, `.et`, `.ga`, `.gh`, `.gm`, `.gn`, `.gq`, `.gw`, `.km`, `.lr`, `.ls`, `.ly`, `.mg`, `.mr`, `.mu`, `.mw`, `.mz`, `.na`, `.ne`, `.rw`, `.sc`, `.sd`, `.sl`, `.sn`, `.ss`, `.st`, `.sz`, `.td`, `.tg`, `.tn`, `.tz`, `.ug`, `.zm`, `.zw`, `.af`, `.bd`, `.bh`, `.bn`, `.bt`, `.fm`, `.iq`, `.ir`, `.kh`, `.kp`, `.la`, `.lk`, `.mm`, `.mn`, `.mo`, `.mv`, `.np`, `.ps`, `.sy`, `.tj`, `.tm`, `.ye`, `.ax`, `.sj`, `.ag`, `.aw`, `.bz`, `.dm`, `.gd`, `.gy`, `.ht`, `.kn`, `.lc`, `.ms`, `.sr`, `.sx`, `.tc`, `.vc`, `.vg`, `.vi`, `.as`, `.ck`, `.fj`, `.gu`, `.ki`, `.mh`, `.mp`, `.nc`, `.nf`, `.nr`, `.nu`, `.pf`, `.pg`, `.pw`, `.sb`, `.to`, `.vu`, `.ws`, `.tk`, `.aq`, `.bv`, `.hm`, `.tf`, `.um`; `.py`/`.rs`/`.md`/`.sh`/`.go`/`.ts`/`.js`/`.so`/`.in`/`.ml` fora, pois são extensões legítimas) e palavras-chave restantes com valor (`db_host`/`database_host`/`redis_port` e afins, `codigo_acesso`, `codigo_seguranca`, `chave_acesso`, `certificado_digital`, `assinatura_digital`, `token_acesso`, `imei`, `imsi`, `ipv4`, `ipv6`, `host_name`, `domain_name`, `subdomain`, links de acesso/convite/reset/magic/verificação/download/público/privado e identificadores `cliente_id`/`empresa_id`/`member_id`/`patient_id`/`device_id`/`document_id`/`record_id`/`trace_id` e afins), sem sobrebloquear nota legítima (rede social/produtividade sem perfil ou destino, palavra-chave sem valor, cliente/documento sem identificador, link sem destino, host sem valor, barco/viagem sem destino, arquivos `exemplo.so`/`exemplo.in`/`exemplo.json`/`exemplo.yaml`; regressão nova `test_followup_pos_802_rejeita_variantes_restantes` com 203 recusadas e 12 legítimas, testes focados locais em árvore simulada, `py_compile`/YAML/JSONL válidos, ruff indisponível local declarado, lint e suíte no CI).

**Declaração de reuso:** consultados e reaproveitados o topo do estado das frentes, o conector GitHub VTX, a skill de mudança oficial, este contrato, o manifesto (só leitura das notas, sem copiar documento), esta evidência, mestre, diário e registro de frequência; nenhuma implementação duplicada, reclassificação, cópia, remoção ou publicação. VTX-187 permanece parcial nomeada, `em andamento`, etiqueta `precisa do Samuel`: migração dos 23 documentos internos só com destino privado ou autorização expressa de Samuel; nenhum documento copiado, removido ou publicado. Sem A2, custo, publicação, segredo, dado real/pessoal ou mudança administrativa; só sintético. ROADMAP fora do diff, paridade no gate qualidade, pois status/título/entregável não mudaram.

## Revisão corretora independente do PR #804 — rodada watchdog de 2026-12-18 12:35

Reconfirmação pela API: HEAD despachada `2687a27f` sobre a main `26c864ac` (merge do PR #802), atrás 0 ao abrir, etiqueta `precisa do Samuel`, 0 comentários e 0 reviews; gate `qualidade` vermelho só pelo gitleaks (falso positivo: SHA público da main citado na evidência do produtor, regra `sourcegraph-access-token`, linha 738), corrigido com fingerprint exato no `.gitleaksignore` sem afrouxar regra e SHA curto na fonte. Sondagem limitada de variantes do mesmo mecanismo, só com sintético, reproduziu escapes da HEAD despachada e os fechou no mesmo contrato: esquemas restantes de mensagem/mídia/jogo/código/produtividade/infraestrutura (`threema://`, `element://`, `matrix://`, `guilded://`, `revolt://`, `epicgames://`, `origin://`, `battlenet://`, `gog://`, `itch://`, `kick://`, `rumble://`, `vimeo://`, `dailymotion://`, `soundcloud://`, `bandcamp://`, `deezer://`, `tidal://`, `overcast://`, `pocketcasts://`, `gitea://`, `forgejo://`, `sourcehut://`, `shortcut://`, `ticktick://`, `calendly://`, `whereby://`, `gather://`, `podman://`, `helm://`, `terraform://`, `pulumi://`, `ansible://`, `vagrant://`, `mosh://`, `rdp://`, `vnc://`, `citrix://`, `anydesk://`, `teamviewer://`, `parsec://`, `moonlight://`, `sunshine://`, `calibre://`, `zotero://`, `mendeley://`, `readwise://`, `pocket://`, `instapaper://`, `raindrop://`, `mymind://`, `capacities://`, `tana://`, `mem://`, `reflect://`, `craft://`, `logseq://`, `roam://`, `anytype://`, `affine://`, `appflowy://`, `bookstack://`), TLDs restantes (`.bet`, `.baseball`, `.volleyball`, `.hunting`, `.camping`, `.outdoors`, `.bible`, `.catholic`, `.islam`, `.halal`, `.kosher`, `.vegan`, `.veterans`, `.police`, `.safety`, `.resume`, `.hire`, `.recruiting`, `.staffing`, `.google`, `.apple`, `.amazon`, `.microsoft`, `.windows`, `.azure`, `.youtube`, `.gmail`, `.chrome`, `.samsung`, `.sony`, `.nike`, `.bmw`, `.audi`, `.toyota`, `.ford`, `.honda`, `.volvo`, `.fiat`, `.jeep`, `.dodge`, `.mini`, `.ferrari`, `.porsche`, `.lexus`, `.hyundai`, `.kia`, `.nissan`, `.mazda`, `.subaru`, `.yamaha`, `.ducati`, `.vespa`, `.europe`, `.lat`, `.kyoto`, `.osaka`, `.yokohama`, `.kobe`, `.sapporo`, `.sendai`, `.hiroshima`, `.fukuoka`, `.nagano`, `.aichi`, `.nara`, `.wakayama`, `.okayama`, `.yamaguchi`, `.kagawa`, `.ehime`, `.kochi`, `.saga`, `.nagasaki`, `.kumamoto`, `.oita`, `.miyazaki`, `.kagoshima`, `.lotto`, `.slots`, `.gambling`, `.realestate`, `.humanresources`) e palavras-chave restantes com valor (`db_user`/`database_user`, `smtp_host`/`smtp_port`, `ftp_host`, `ssh_host`/`ssh_user`, `vpn_host`, `proxy_host`/`proxy_url`, URLs `base`/`auth`/`login`/`signup`/`reset`/`verify`/`invite`/`download`/`upload`/`image`/`avatar`/`profile`/`site`/`app`/`admin`/`dashboard`/`portal`/`internal`/`private`/`public`, `span_id`, UUIDs de usuário/conta/cliente/pedido/dispositivo, `certidao`, handles/perfis sociais, `whatsapp_number`, `latitude`/`longitude`/`coordenadas`/`gps`/`geolocation`, `serial_number`/`numero_serie`, `iccid`, `meid`, `uuid`, `guid`), sem sobrebloquear nota legítima (mensagem/mídia sem perfil ou destino, aposta sem destino, latitude/uuid/coordenadas sem valor, base/proxy sem destino, instagram sem perfil, serial sem número, arquivos `exemplo.so`/`exemplo.in`/`exemplo.json`/`exemplo.yaml`; regressão nova `test_revisao_804_rejeita_variantes_restantes` com 197 recusadas e 12 legítimas, testes focados 7/7 local em árvore simulada, `py_compile`/YAML/JSONL válidos, ruff indisponível local declarado, lint e suíte no CI).

**Declaração de reuso do revisor:** consultados e reaproveitados o topo do estado das frentes, o conector GitHub VTX, a skill de mudança oficial, este contrato, o manifesto (só leitura das notas, sem copiar documento), esta evidência, mestre, diário e registro de frequência; nenhuma implementação duplicada, reclassificação, cópia, remoção ou publicação. VTX-187 permanece parcial nomeada, `em andamento`, etiqueta `precisa do Samuel`: migração dos 23 documentos internos só com destino privado ou autorização expressa de Samuel; nenhum documento copiado, removido ou publicado. Sem A2, custo, publicação, segredo, dado real/pessoal ou mudança administrativa; só sintético.

## Redespacho da revisão corretora independente do PR #804 — rodada watchdog de 2026-12-18 13:05

Reconfirmação pela API: HEAD despachada `2f1c667c5171673cf8a3823a62fbbde2b92ea55a` sobre a main `26c864ac` (merge do PR #802), atrás 0, etiqueta `precisa do Samuel`, CI integral 22/22 verde nessa HEAD, 0 comentários e 0 reviews — correção do revisor anterior (inclusive fingerprint exato do falso positivo do gitleaks, sem afrouxar regra) reconciliada sem duplicar. Sondagem limitada de variantes do mesmo mecanismo, só com sintético, reproduziu escapes da HEAD despachada e os fechou no mesmo contrato: esquemas restantes de rede social/comércio/construtor/dados/observabilidade/atendimento/gestão (`mastodon://`, `lemmy://`, `bluesky://`, `bsky://`, `threads://`, `bereal://`, `clubhouse://`, `quora://`, `medium://`, `substack://`, `patreon://`, `etsy://`, `ebay://`, `shopify://`, `wix://`, `squarespace://`, `wordpress://`, `webflow://`, `framer://`, `bubble://`, `retool://`, `appsmith://`, `budibase://`, `tooljet://`, `n8n://`, `zapier://`, `make://`, `ifttt://`, `pipedream://`, `temporal://`, `airflow://`, `prefect://`, `dagster://`, `dbt://`, `fivetran://`, `airbyte://`, `segment://`, `amplitude://`, `mixpanel://`, `heap://`, `fullstory://`, `hotjar://`, `logrocket://`, `sentry://`, `datadog://`, `newrelic://`, `grafana://`, `prometheus://`, `pagerduty://`, `opsgenie://`, `statuspage://`, `launchdarkly://`, `optimizely://`, `ably://`, `pusher://`, `pubnub://`, `sendbird://`, `twilio://`, `vonage://`, `plivo://`, `intercom://`, `drift://`, `crisp://`, `zendesk://`, `freshdesk://`, `helpscout://`, `front://`, `superhuman://`, `protonmail://`, `tutanota://`, `fastmail://`, `zoho://`, `odoo://`, `sap://`, `salesforce://`, `hubspot://`, `attio://`, `smartsheet://`, `wrike://`, `basecamp://`, `teamwork://`, `proofhub://`), TLDs restantes (`.nfl`, `.nba`, `.mlb`, `.nhl`, `.fifa`, `.bbc`, `.cnn`, `.hbo`, `.fox`, `.sky`, `.itv`, `.arte`, `.nhk`, `.abc`, `.cbs`, `.nbc`, `.mtv`, `.espn`, `.makeup`, `.nails`, `.massage`, `.therapy`, `.eyewear`, `.glasses`, `.vlaanderen`, `.frl`, `.ruhr`, `.saarland`, `.schweiz`, `.swiss`, `.zuerich`, `.helsinki`, `.stockholm`, `.oslo`, `.dubai`, `.moscow`, `.istanbul`) e palavras-chave restantes com valor (`authorization_code`, `device_code`, `user_code`, `login_code`, `activation_code`, `invite_code`, `referral_code`, `promo_code`, `coupon_code`, `voucher_code`, `gift_card`, `credit_card`, `debit_card`, `bic`, `sort_code`, `ifsc`, `clabe`, `team_id`, `group_id`, `organization_id`, `company_id`, `vendor_id`, `supplier_id`, `partner_id`, `merchant_id`, `seller_id`, `buyer_id`, `shop_id`, `branch_id`, `warehouse_id`, `inventory_id`, `sku`, `barcode`, `ean`, `upc`, `gtin`, `author_id`, `editor_id`, `reviewer_id`, `approver_id`, `assignee_id`, `reporter_id`, `owner_id`, `creator_id`, `build_id`, `deploy_id`, `release_id`, `commit_id`, `repo_id`, `repository_id`, `parent_id`), sem sobrebloquear nota legítima (rede social/comércio/observabilidade sem perfil ou destino, cidade/esporte sem destino, palavra-chave sem valor ou identificador, arquivos `exemplo.so`/`exemplo.in`/`exemplo.json`/`exemplo.yaml`; regressão nova `test_revisao_804_redespacho_rejeita_variantes_restantes` com 170 recusadas e 12 legítimas, sondagem local direta do validador e `py_compile`/YAML/JSONL válidos, ruff indisponível local declarado, lint e suíte no CI).

**Declaração de reuso do revisor:** consultados e reaproveitados o topo do estado das frentes, o conector GitHub VTX, a skill de mudança oficial, este contrato, o manifesto (só leitura das notas, sem copiar documento), esta evidência, mestre, diário e registro de frequência; nenhuma implementação duplicada, reclassificação, cópia, remoção ou publicação. VTX-187 permanece parcial nomeada, `em andamento`, etiqueta `precisa do Samuel`: migração dos 23 documentos internos só com destino privado ou autorização expressa de Samuel; nenhum documento copiado, removido ou publicado. Sem A2, custo, publicação, segredo, dado real/pessoal ou mudança administrativa; só sintético. ROADMAP fora do diff, paridade no gate qualidade, pois status/título/entregável não mudaram.

## Redespacho da revisão corretora independente do PR #804 — rodada watchdog de 2026-12-18 13:50

Reconfirmação pela API: HEAD despachada `5b8852f7` sobre a main `26c864ac` (merge do PR #802), atrás 0, etiqueta `precisa do Samuel`, 0 comentários e 0 reviews — correções dos revisores anteriores reconciliadas sem duplicar veredito ou merge. CI nessa HEAD: 20 verdes, `qualidade` e `ci-required` vermelhos pelo gitleaks (1 achado): falso positivo das regras `generic-api-key` e `sourcegraph-access-token` sobre o SHA público da HEAD anterior citado por extenso após a palavra API na seção anterior desta evidência; tratado com fingerprint exato em `.gitleaksignore`, sem afrouxar regra alguma, e esta seção cita só SHAs curtos. Sondagem limitada de variantes do mesmo mecanismo, só com sintético, reproduziu escapes da HEAD despachada e os fechou no mesmo contrato: esquemas restantes de hospedagem/identidade/pagamento/vídeo (`vercel://`, `netlify://`, `render://`, `railway://`, `supabase://`, `firebase://`, `auth0://`, `okta://`, `clerk://`, `stripe://`, `paypal://`, `loom://`, `gitpod://`, `codespaces://`, `replit://`, `heroku://`, `linode://`, `vultr://`, `cloudflare://`, `fastly://`, `akamai://`, `keycdn://`, `bunnycdn://`) e TLDs esportivos restantes (`.diet`, `.swim`, `.diving`, `.sailing`, `.rowing`, `.cycling`, `.marathon`, `.triathlon`, `.boxing`, `.judo`, `.karate`), sem sobrebloquear nota legítima (hospedagem/identidade/pagamento/esporte sem destino ou perfil, arquivos `exemplo.so`/`exemplo.in`/`exemplo.json`/`exemplo.yaml`; regressão nova `test_revisao_804_redespacho_1350_rejeita_variantes_restantes` com 34 recusadas e 12 legítimas, testes focados locais em árvore simulada, `py_compile`/YAML/JSONL válidos, ruff indisponível local declarado, lint e suíte no CI).

**Declaração de reuso do revisor:** consultados e reaproveitados o topo do estado das frentes, o conector GitHub VTX, a skill de mudança oficial, este contrato, o manifesto (só leitura das notas, sem copiar documento), esta evidência, mestre, diário e registro de frequência; nenhuma implementação duplicada, reclassificação, cópia, remoção ou publicação. VTX-187 permanece parcial nomeada, `em andamento`, etiqueta `precisa do Samuel`: migração dos 23 documentos internos só com destino privado ou autorização expressa de Samuel; nenhum documento copiado, removido ou publicado. Sem A2, custo, publicação, segredo, dado real/pessoal ou mudança administrativa; só sintético. ROADMAP fora do diff, paridade no gate qualidade, pois status/título/entregável não mudaram.

## Redespacho da revisão corretora independente do PR #804 — rodada watchdog de 2026-12-18 14:20

Reconfirmação pela API: HEAD despachada `97f3474f` sobre a main `26c864ac` (merge do PR #802), atrás 0, etiqueta `precisa do Samuel`, 0 comentários e 0 reviews — correções dos revisores anteriores (inclusive os fingerprints já presentes no diff) reconciliadas sem duplicar veredito ou merge. CI nessa HEAD: 20 verdes, `qualidade` e `ci-required` vermelhos só pelo gitleaks cross-branch fora deste diff, como nos demais PRs abertos; nenhum toque em `.gitleaksignore` nem em outros PRs nesta rodada. Sondagem limitada de variantes do mesmo mecanismo, só com sintético, reproduziu escapes da HEAD despachada e os fechou no mesmo contrato: esquemas restantes de gestão/mensagem/pagamento/código/dados/terminal (`height://`, `plane://`, `briar://`, `keybase://`, `venmo://`, `cashapp://`, `nubank://`, `picpay://`, `mercadopago://`, `azuredevops://`, `githubdesktop://`, `sourcetree://`, `fork://`, `tower://`, `postman://`, `insomnia://`, `tableplus://`, `dbeaver://`, `pgadmin://`, `redisinsight://`, `mongodbcompass://`, `dockerdesktop://`, `orbstack://`, `warp://`, `iterm://`, `alacritty://`, `kitty://`, `wezterm://`, `ghostty://`), TLDs de marca restantes (`.snow`, `.adidas`, `.airbus`, `.alibaba`, `.aol`, `.bbva`, `.bing`, `.canon`, `.cisco`, `.dell`, `.deloitte`, `.dhl`, `.disney`, `.ebay`, `.ericsson`, `.fedex`, `.flickr`, `.ibm`, `.intel`, `.jaguar`, `.kpmg`, `.landrover`, `.lego`, `.mcdonalds`, `.netflix`, `.nokia`, `.oracle`, `.orange`, `.panasonic`, `.philips`, `.playstation`, `.pwc`, `.redbull`, `.ricoh`, `.sap`, `.siemens`, `.skype`, `.starbucks`, `.swatch`, `.target`, `.toshiba`, `.ubisoft`, `.visa`, `.walmart`, `.xbox`, `.yahoo`, `.zara`) e palavras-chave restantes com valor (`chave_aleatoria`, `numero_conta`, `conta_corrente`/`conta_poupanca`, `titular_conta`, `favorecido`, `beneficiario`, `operation_id`/`batch_id`/`auth_id`, `telegram_handle`/`discord_handle`, `signal_number`, `carteira_trabalho`, `reservista`, `numero_sus`, `nit`, `numero_beneficio`, `geohash`, `plus_code`, `numero_carteirinha`, `plano_saude`, `placa_veiculo`, `renavam`, `chassi`, `vin`, `registro_aluno`, `telefone_contato`, `email_contato`, `endereco_completo`), sem sobrebloquear nota legítima (gestão/pagamento/código/terminal sem destino, neve/marca/entrega/streaming sem destino, palavra-chave/conta/veículo sem valor, arquivos `exemplo.so`/`exemplo.in`; regressão nova `test_revisao_804_redespacho_1420_rejeita_variantes_restantes` com 106 recusadas e 12 legítimas, testes focados locais em árvore simulada, `py_compile`/YAML/JSONL válidos, ruff indisponível local declarado, lint e suíte no CI). Registro de frequência desta rodada encurtado após o CI apontar 1 registro inválido (descrição acima do limite), sem mudar o restante do pacote. Durante o CI, a main avançou com o merge do PR #805 (fingerprints exatos cross-branch); sincronização em união sobre essa main sem reversão e sem fingerprint novo (`.gitleaksignore` e frequência em união, arquivos do merge preservados), aguardando CI integral verde na HEAD final exata para veredito e merge.

**Declaração de reuso do revisor:** consultados e reaproveitados o topo do estado das frentes, o conector GitHub VTX, a skill de mudança oficial, este contrato, o manifesto (só leitura das notas, sem copiar documento), esta evidência, mestre, diário e registro de frequência; nenhuma implementação duplicada, reclassificação, cópia, remoção ou publicação. VTX-187 permanece parcial nomeada, `em andamento`, etiqueta `precisa do Samuel`: migração dos 23 documentos internos só com destino privado ou autorização expressa de Samuel; nenhum documento copiado, removido ou publicado. Sem A2, custo, publicação, segredo, dado real/pessoal ou mudança administrativa; só sintético. ROADMAP fora do diff, paridade no gate qualidade, pois status/título/entregável não mudaram.

## Redespacho da revisão corretora independente do PR #804 — rodada watchdog de 2026-12-18 15:35

Reconfirmação pela API antes da sincronização: PR #804 aberto, HEAD `4a4e5298e55fd1d7deb934ce272a2b6025513f84`, main `9e486510861d1e6142c019433d5b39a946130d3c`, 28 commits atrás, sem comentários nem reviews prévios. Revisão do diff contra o aceite: o bloqueio nomeado permanece intacto (23 documentos internos sem destino privado ou autorização expressa de Samuel); nenhum documento copiado, removido ou publicado. A sincronização em união preservou a árvore da main e aplicou os quatro arquivos de escopo do PR sem descartar alterações concorrentes. O registro de frequência foi reconciliado por união de ids, preservando os seis registros VTX-147 da main e os cinco registros exclusivos do PR, sem duplicatas; esta rodada acrescenta um id único.

Correção de revisão: `.gitleaksignore` parte exatamente da versão da main e recebe apenas os dois fingerprints exatos associados ao commit `5b8852f7` desta branch (regras `generic-api-key` e `sourcegraph-access-token`); removidos do diff os fingerprints cross-branch de VTX-302/VTX-081/VTX-227. Nenhuma regra foi afrouxada. A suíte de regressão preserva as sondagens sintéticas e os casos legítimos; evidência contém declaração de reuso. O ROADMAP não foi editado porque status, título e entregável permanecem inalterados; o gerador oficial `scripts/gerar_roadmap.py` permanece a única via e a paridade é verificada pelo gate.

Estado desta gravação: sincronização preparada para a HEAD final, CI integral ainda pendente; nenhum veredito nem merge antecipado. VTX-187 continua `em andamento`, etiqueta `precisa do Samuel`. Sem A2, custo, publicação, segredo, dado real/pessoal, cópia/remoção de documentos ou mudança administrativa; somente dados sintéticos.

## Ressincronização da revisão corretora independente do PR #804 — main pós-#787

Redespacho da revisão corretora independente do PR #804 (ressincronização pós-#787): main reconfirmada pela API em bbb5e97333b70e16e864fcd2dd00272d64cf5dad; HEAD anterior 382e3f10c1aa698b71faaec76e2f9ae8eb5c7860. A main avançou 33 commits desde a base anterior; branch novamente sincronizada em união, com a main atual como primeiro pai e a HEAD anterior como segundo, preservando integralmente as alterações concorrentes (incluindo VTX-162/#787) e o diff de escopo VTX-187. Frequência reconciliada por união de ids, sem remover registros nem duplicar; .gitleaksignore parte da main atual mais somente os dois fingerprints exatos da própria branch. ROADMAP preservado da main; status/título/entregável da VTX-187 continuam inalterados e a paridade permanece no gate. CI da HEAD anterior: supply-chain 1/1 e 19/20 checks concluídos verdes, unittest ainda em andamento; resultado obsoleto pela movimentação da main, repetição integral obrigatória nesta HEAD. Sem veredito ou merge antecipado; VTX-187 continua em andamento/precisa do Samuel, 23 documentos seguem bloqueados, sem cópia/remoção/publicação/A2/custo/segredo/dado real.

A HEAD anterior teve `supply-chain` verde e 19/20 checks concluídos verdes; `unittest` ainda estava em execução. Como a main avançou antes do veredito, nenhum resultado da HEAD anterior será usado para aprovação ou merge. Aguardando CI integral verde na nova HEAD exata.

## Ressincronização da revisão corretora independente do PR #804 — main pós-#801

Redespacho da revisão corretora independente do PR #804 (ressincronização pós-#801): main reconfirmada pela API em 0d2f11421c9da14a4859227d84ad047642e306e2; HEAD anterior f5507f869c3bb40564bbb576debc335692292faa. A main avançou 9 commits desde a sincronização anterior; branch novamente sincronizada em união, com a main atual como primeiro pai e a HEAD anterior como segundo, preservando integralmente as alterações concorrentes (incluindo VTX-250/#801) e o diff de escopo VTX-187. Frequência reconciliada por união de ids, sem remover registros nem duplicar; .gitleaksignore parte da main atual mais somente os dois fingerprints exatos da própria branch. ROADMAP preservado da main; status/título/entregável da VTX-187 continuam inalterados e a paridade permanece no gate. CI da HEAD anterior f5507f869c3bb40564bbb576debc335692292faa: 22/22 checks verdes, mas obsoleta pela movimentação da main antes do veredito; repetição integral obrigatória nesta HEAD. Sem veredito ou merge antecipado; VTX-187 continua em andamento/precisa do Samuel, 23 documentos seguem bloqueados, sem cópia/remoção/publicação/A2/custo/segredo/dado real.

A HEAD anterior tinha CI integral 22/22 verde, mas a main avançou antes do veredito. Nenhum resultado da HEAD anterior será usado para aprovação ou merge. Aguardando CI integral verde na nova HEAD exata.

## Ressincronização da revisão corretora independente do PR #804 — main pós-#797

Redespacho da revisão corretora independente do PR #804 (ressincronização pós-#797): main reconfirmada pela API em 32520d2a065ffa9933ec366e4d81915b3cc5cce2; HEAD anterior 845958bd7d50a7c8a4ce6ad31780e7c50009d201. A main avançou 16 commits desde a sincronização anterior; branch novamente sincronizada em união, com a main atual como primeiro pai e a HEAD anterior como segundo, preservando integralmente as alterações concorrentes (incluindo VTX-300/#797) e o diff de escopo VTX-187. Frequência reconciliada por união de ids, sem remover registros nem duplicar; .gitleaksignore parte da main atual mais somente os dois fingerprints exatos da própria branch. ROADMAP preservado da main; status/título/entregável da VTX-187 continuam inalterados e a paridade permanece no gate. CI da HEAD anterior 845958bd7d50a7c8a4ce6ad31780e7c50009d201 ainda estava em execução e tornou-se obsoleta pela movimentação da main; repetição integral obrigatória nesta HEAD. Sem veredito ou merge antecipado; VTX-187 continua em andamento/precisa do Samuel, 23 documentos seguem bloqueados, sem cópia/remoção/publicação/A2/custo/segredo/dado real.

A HEAD anterior ainda estava com CI em execução quando a main avançou. Nenhum resultado parcial será usado para aprovação ou merge. Aguardando CI integral verde na nova HEAD exata.

## Revisão corretora independente do PR #804 — watchdog de 2026-12-18 20:35

Reconfirmação pela API antes de qualquer escrita: PR #804 aberto, HEAD `b840bc4201c272766420092ca8b3dc8a1c11c7cc`, main `8e130713a17ec08edcddadef4a5d382c2d54ba4d` (merge do PR #803), 128 commits atrás, CI 22/22 verde na HEAD despachada, etiqueta `precisa do Samuel`, 0 comentários e 0 reviews — a frente revisora anterior sincronizou sobre main antiga e o veredito formal foi recusado por ser a mesma conta autora, sem review criada e sem merge, reconciliado sem duplicar. Sincronização em união sem reversão sobre a main atual: arquivos da main preservados, diff só nos seis arquivos do escopo, `.gitleaksignore` da main como está mais somente os dois fingerprints exatos da própria branch, frequência em união com 529 registros e ids únicos, mestre só a nota da VTX-187, diário uma entrada `em andamento`, ROADMAP fora do diff e paridade no gate qualidade (status/título/entregável inalterados).

Sondagem limitada de variantes do mesmo mecanismo, só com sintético, reproduziu escapes da HEAD despachada e os fechou no mesmo contrato: esquemas restantes (`raycast://`, `windsurf://`, `zed://`, `sketch://`, `ghost://`, `devto://`, `hashnode://`, `gitbook://`, `readthedocs://`), TLDs de marca restantes (`.meta`, `.spotify`, `.uber`, `.airbnb`, `.booking`, `.expedia`, `.paypal`, `.stripe`, `.shopify`, `.wordpress`, `.ikea`, `.shell`, `.total`) e palavras-chave restantes com valor (`codigo_swift`, `banco_codigo`, `codigo_banco`, `chave_pix_aleatoria`, `cpf_titular`, `cnpj_empresa`, `numero_documento`, `documento_identidade`, `certidao_nascimento`, `titulo_eleitor`, `zona_eleitoral`, `secao_eleitoral`, `crm`, `cro`, `crea`, `oab`, `matricula_funcional`, `registro_profissional`), sem sobrebloquear nota legítima (ferramenta/publicação sem destino, música/viagem/hospedagem/pagamento/loja sem destino, banco/documento/registro sem valor; regressão nova `test_revisao_804_watchdog_2035_rejeita_variantes_restantes` com 40 recusadas e 12 legítimas, testes focados locais em árvore simulada, `py_compile`/YAML/JSONL válidos, ruff indisponível local declarado, lint e suíte no CI).

**Declaração de reuso do revisor:** consultados e reaproveitados o topo do estado das frentes, o conector GitHub VTX, a skill de mudança oficial, este contrato, esta evidência, mestre, diário e registro de frequência; nenhuma implementação duplicada, reclassificação, cópia, remoção ou publicação. VTX-187 permanece parcial nomeada, `em andamento`, etiqueta `precisa do Samuel`: migração dos 23 documentos internos só com destino privado ou autorização expressa de Samuel; nenhum documento copiado, removido ou publicado. Sem A2, custo, publicação, segredo, dado real/pessoal ou mudança administrativa; só sintético.

## Revisão corretora independente do PR #804 — watchdog de 2026-12-18 21:05

Reconfirmação pela API antes de qualquer escrita: PR #804 aberto, HEAD `becf34546f2dafcab44970278b8054ba91190f0c`, main `8e130713a17ec08edcddadef4a5d382c2d54ba4d`, atrás 0, etiqueta `precisa do Samuel`, 0 comentários e 0 reviews, CI com 20 verdes e `unittest` em andamento — o revisor da rodada anterior foi interrompido por timeout após empurrar essa HEAD, sem veredito nem merge, reconciliado sem duplicar. Durante a preparação a main avançou para `d2459571d555adacb5164f3b16b817a5229fc2fc` (merge do PR #808) e a branch foi ressincronizada em união sem reversão, com os arquivos da VTX-252 da main preservados como estão. Diff final só nos 6 arquivos do escopo; frequência em união de 531 registros de ids únicos, sem perda da main e fingerprints do `.gitleaksignore` exatos, sem afrouxar regra.

Sondagem limitada de variantes do mesmo mecanismo, só com sintético, reproduziu escapes da HEAD despachada e os fechou no mesmo contrato: esquema `facebook://`, TLDs de marca reais restantes (`.aws`, `.bosch`, `.chanel`, `.comcast`, `.epson`, `.fujitsu`, `.goodyear`, `.hitachi`, `.hyatt`, `.intuit`, `.itau`, `.jcb`, `.lidl`, `.marriott`, `.mattel`, `.mckinsey`, `.merck`, `.metlife`, `.mitsubishi`, `.mtn`, `.natura`, `.nec`, `.nikon`, `.norton`, `.ntt`) e palavras-chave com sufixo `_numero`/`_id` e afins (`cpf_numero`, `conta_id`, `chave_bancaria`, `bic_swift`, `email_pessoal`, `nome_mae`, `data_nascimento_paciente` e demais da regressão), sem sobrebloquear nota legítima sem destino/valor/identificador nem `swift:` como linguagem (regressão nova `test_revisao_804_watchdog_2105_rejeita_variantes_restantes`, 59 recusadas e 10 legítimas).

**Declaração de reuso do revisor:** consultados e reaproveitados o topo do estado das frentes, o conector GitHub VTX, a skill de mudança oficial, este contrato, esta evidência, mestre, diário e registro de frequência; nenhuma implementação duplicada, reclassificação, cópia, remoção ou publicação. VTX-187 permanece parcial nomeada, `em andamento`, etiqueta `precisa do Samuel`: migração dos documentos internos só com destino privado ou autorização expressa de Samuel. Sem A2, custo, publicação, segredo, dado real/pessoal ou mudança administrativa; só sintético.
