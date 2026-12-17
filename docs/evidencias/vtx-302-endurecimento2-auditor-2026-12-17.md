# VTX-302 — segundo endurecimento fail-closed do auditor (2026-12-17)

Rodada somente-leitura sobre a `main` `9446168` do `vtx-core`, em
2026-12-17 (America/Sao_Paulo), sem duplicar os PRs abertos #679
(VTX-252), #680 (VTX-187), #681 (VTX-158) e #682 (VTX-227). O restante
nomeado segue com dono Samuel (proteção de branch B-09, intenção dos
quatro não referenciados e token de leitura para alertas); esta rodada
fecha o restante executável sem A2 encontrado por auditoria adversarial
do próprio auditor, com amostras sintéticas. Nenhuma visibilidade,
permissão, proteção, publicação ou conteúdo de repositório foi alterado;
valores de segredo nunca foram impressos nem gravados, só contagens,
tipos e localização.

## Superfícies reverificadas somente-leitura

Inventário do owner pela API: nove repositórios, todos públicos,
nenhum fork, nenhum arquivado; Pages só em `painel-central` e
`pub-policy`; nenhum declara homepage. Secret scanning e push
protection `enabled` nos nove de nove (A2-2026-006/A2-2026-007);
Dependabot security updates `disabled` nos nove (habilitar é A2, não
executado). Ruleset `29515867` da `main` do `vtx-core` ativo, sem
bypass, `allow_auto_merge: false`; as outras oito branches padrão
seguem sem proteção (B-09, dono Samuel). Fato novo desde a rodada
anterior: o primeiro run **agendado** da cobertura contínua concluiu
com sucesso (run `50063745192`, evento `schedule`, 2026-12-17 13:27
UTC, sobre a `main` `0fe18bdf`), além do run manual `49964271472`.
Mestre `em andamento`, diário 2026-12-17 uma entrada `em andamento` e
ROADMAP listando a VTX-302 entre as pendentes.

## Lacunas fail-open reproduzidas e fechadas

Auditoria adversarial de `scripts/auditar_superficies_publicas.py`
com amostras sintéticas reproduziu, antes da correção:

1. **Atribuição composta e JSON não contavam.** Só a palavra isolada
   casava: `client_secret`, `access_token`, `api_token`, `credencial`
   e chave JSON entre aspas (`"token": "…"`) passavam sem contagem, e
   senha entre aspas com espaços era cortada no primeiro espaço. Agora
   a chave é classificada por segmento (chave que fala do segredo sem
   contê-lo, como `token_count`/`secret_scanning`, continua fora) e o
   valor entre aspas é capturado inteiro.
2. **Máscara embutida escondia valor.** `abc***def…`, `secrets.valor`
   e `<valor-qualquer>` contavam como mascarados. Agora máscara só
   como valor inteiro (`***`, `****1234`), referência `secrets.NOME`
   só com nome de variável e `<…>` só com palavra de placeholder.
3. **Padrões conhecidos ausentes.** `Authorization: Basic …`, JWT,
   CNPJ formatado, bloco PGP de chave privada e token de serviço
   (Slack/Stripe/GitLab/npm) contavam zero. Agora são achado
   confirmado, como os padrões anteriores.
4. **Arquivo aninhado era decidido pela extensão.** Zip renomeado
   (`payload`, `payload.bin`, nome com espaço no fim), `.bz2`/`.xz`,
   gzip contendo zip e texto UTF-16 contavam zero sem lacuna; `.7z`
   idem. Agora a assinatura decide (zip/gzip/bz2/xz/tar), UTF-16/32 é
   decodificado, formato sem leitor na biblioteca padrão (7z/rar) e
   membro link de tar viram lacuna nomeada.
5. **Nome de entrada ecoava padrão sensível.** O relatório lista nomes
   de entradas e lacunas com o nome: padrão no nome do arquivo vazaria
   pelo próprio relatório. Agora o padrão no nome é contado e o nome
   sai como marcador, sem ecoar o valor.
6. **Status não confirmado era silêncio.** Push protection desligada
   ou status ausente (`None`) de secret scanning/push protection,
   visibilidade diferente do inventário e branch padrão sem proteção
   não geravam lacuna. Agora cada um vira lacuna nomeada com dono A2
   (B-09 incluído); lacuna não muda o código de saída.
7. **Inventário fixo não via repositório novo.** A lista dos nove era
   conferida só contra si mesma: repositório público novo do owner
   ficaria fora da auditoria com run verde. Sem `--repo`, o auditor
   agora confere os públicos do owner contra o inventário: novo é
   achado confirmado (reprova o run), conhecido fora da lista pública
   ou endpoint inacessível é lacuna nomeada.
8. **Paginação truncada/malformada saía como total.** Teto de 20
   páginas com lote cheio e resposta não-lista retornavam status 200
   com contagem parcial; item malformado da API derrubava o auditor.
   Agora truncamento/malformação vira status 0 (lacuna nomeada,
   `abertos=null`, nunca zero) e item não-dict é ignorado sem exceção.

## Testes e limites

`tests/test_vtx302_auditor_superficies.py` ganha 8 regressões
sintéticas dos itens acima (19 testes no arquivo; 26 com
`tests/test_auditar_superficies_publicas.py`, executados localmente
pelo produtor). Limites declarados: a amostra continua sendo amostra
(1 artefato e 1 log por repositório, cauda de 400 linhas, primeiro job
do run); CPF sem formatação continua fora (11 dígitos colidem com
identificador comum) e e-mail só conta; ausência absoluta não é
afirmada. Ruff e suíte completa conforme registro no corpo do PR; CI
integral na HEAD exata decide.

## Estado da VTX-302

VTX-302 permanece **parcial nomeada**, sem conclusão: proteção de
branch B-09 nas oito branches padrão, intenção individual dos quatro
não referenciados (`acestep-runpod`, `percept-drive`, `pub-policy`,
`tek-token`) e token de leitura para alertas no agendamento são
decisões A2 de Samuel, não executadas aqui. ROADMAP sem diff esperado
(status efetivo, título e entregável inalterados); regeneração somente
por `scripts/gerar_roadmap.py`, paridade no gate qualidade. Produtor
não mescla nem revisa o próprio PR.

## Correção do revisor independente (2026-12-17)

Sondagem adversarial sintética do revisor reproduziu variantes ainda
fail-open e fechou no mesmo auditor, com regressões: chave composta em
camelCase/PascalCase (`clientSecret`, `apiToken`, `accessKey`,
`privateKey`) não contava — agora segmenta também na transição de
caixa, sem disparar em `tokenCount`/`secretScanning`; esquema
`Authorization: Token`, chave temporária AWS `ASIA…`, chave Google
`AIza…` e `sk-proj-…` são achado; texto UTF-32 sem BOM contava zero —
agora decodificado; arquivo `.zst`/zstd por assinatura vira lacuna
nomeada sem leitor na biblioteca padrão; resposta paginada sem a
chave esperada (`artifacts`/`workflows`) saía como zero — agora status
0/lacuna; item malformado do inventário do owner (sem `full_name` ou
`private` não booleano) era ignorado em silêncio — agora lacuna
nomeada sem ecoar conteúdo. Testes do arquivo: 22 (19 do produtor + 3
do revisor), reexecutados localmente pelo revisor; ruff indisponível
local (declarado), CI integral na HEAD final exata decide. VTX-302
segue parcial nomeada, pendências A2 de Samuel inalteradas.

## Declaração de reuso

Reaproveitados: `scripts/auditar_superficies_publicas.py` e
`.github/workflows/vtx-302-auditar-superficies.yml` existentes (o
workflow não muda: mesmas permissões somente-leitura, sem segredo; o
inventário do owner usa a mesma API pública de leitura), o helper
`custom.github-vtx` da coordenação para as leituras e as evidências
anteriores da VTX-302 como base. Nenhum código novo de auditoria foi
criado; o pacote endurece o auditor existente e adiciona teste,
evidência, seção no relatório e reconciliação.
