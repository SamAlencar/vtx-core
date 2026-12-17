# VTX-302 — endurecimento fail-closed do auditor de superfícies (2026-12-17)

Rodada somente-leitura sobre a `main` `a845300e` do `vtx-core` (nenhum
PR aberto ao despachar), em 2026-12-17 08:45 America/Sao_Paulo. O
primeiro run da cobertura contínua já estava registrado e reconciliado
(run `49964271472`, sucesso, evidência
[vtx-302-primeiro-run-cobertura-2026-12-17.md](vtx-302-primeiro-run-cobertura-2026-12-17.md);
proposta dos bloqueios mesclada no PR #641, merge `83cc528a`). O
restante nomeado segue com dono Samuel (proteção de branch B-09,
intenção dos quatro não referenciados e token de leitura para
alertas); esta rodada fecha o restante executável sem A2 encontrado
por auditoria adversarial do próprio auditor, com amostras
sintéticas. Nenhuma visibilidade, permissão, proteção, publicação ou
conteúdo de repositório foi alterado; valores de segredo nunca foram
impressos nem gravados, só contagens e localização.

## Superfícies reverificadas somente-leitura

Inventário do owner pela API: nove repositórios, todos públicos,
nenhum fork, nenhum arquivado; Pages só em `painel-central` e
`pub-policy`; nenhum declara homepage. Secret scanning e push
protection `enabled` nos nove de nove (A2-2026-006/A2-2026-007);
Dependabot security updates `disabled` nos nove (habilitar é A2, não
executado). Ruleset `29515867` da `main` do `vtx-core` ativo, sem
bypass, `allow_auto_merge: false`; as outras oito branches padrão
seguem sem proteção (B-09, dono Samuel). Mestre `em andamento`
(reconciliado de `a fazer`, mesmo status efetivo do diário),
diário 2026-12-17 uma entrada `em andamento` e ROADMAP listando a
VTX-302 entre as pendentes.

## Lacunas fail-open reproduzidas e fechadas

Auditoria adversarial de `scripts/auditar_superficies_publicas.py`
com amostras sintéticas reproduziu, antes da correção:

1. **Atribuição não mascarada não era achado.** Atribuições de chave/senha com valor em claro contavam em `atribuicao_nao_mascarada`, mas o
   padrão não estava em `PADROES_ACHADO`: o run saía verde com
   atribuição de segredo em claro na amostra de artefato/log. Agora
   é achado confirmado (reprova o run), com placeholder óbvio fora
   da contagem: `***`, `${{ secrets.… }}`, referência `$VAR`/`<…>`,
   `exemplo`/`example`/`placeholder`/`redacted`/`changeme`/`xxxx` e
   literais `null`/`none`/`false`/`true`.
2. **Entrada duplicada de ZIP escondia a primeira.** A leitura pelo
   nome devolve só a última entrada homônima; token sintético na
   primeira e texto limpo na segunda contava zero. Agora lê pelo
   `ZipInfo` de cada entrada.
3. **Arquivo aninhado comprimido não era inspecionado.** Só `.tar`
   (caixa exata) era aberto; `.tar.gz`/`.tgz`/`.gz` dentro do
   artefato contavam zero. Agora abre `.tar`, `.tar.gz`, `.tgz` e
   `.gz` com caixa ignorada e teto de profundidade 3; gzip com
   assinatura tar é escaneado membro a membro sem dupla contagem.
4. **Entrada acima do teto era pulada em silêncio.** Entrada de ZIP
   ou membro de tar acima de 5.000.000 bytes e cauda de gzip acima
   de 20.000.000 bytes não geravam lacuna. Agora cada uma vira
   lacuna nomeada com nome e tamanho, sem alegação de ausência.
5. **Gzip corrompido derrubava o auditor.** `EOFError` não tratado
   encerrava o run sem relatório. Agora gzip ilegível/truncado e
   entrada ilegível viram lacuna nomeada.
6. **Endpoint de alertas inacessível não virava lacuna.** No
   primeiro run os alertas retornaram 403 nos nove repositórios e
   mesmo assim `lacunas` saiu `[]`, contra o contrato do próprio
   script. Agora cada tipo de alerta não consultável vira lacuna
   nomeada (`abertos=null, não zero`), alerta aberto de code
   scanning/Dependabot vira lacuna de triagem com dono Samuel,
   releases inacessíveis e branch padrão ausente da listagem também
   são lacunas. Lacuna não muda o código de saída; achado confirmado
   segue reprovando o run.

## Testes e limites

Teste novo `tests/test_vtx302_auditor_superficies.py` com amostras
sintéticas cobre os seis itens (atribuição achado/placeholder,
duplicada, `.tar.gz` e `.gz` aninhados, gzip-tar sem dupla contagem,
teto com lacuna, gzip corrompido sem exceção e 403 de alertas como
lacuna). Limites declarados: a amostra continua sendo amostra (1
artefato e 1 log por repositório, cauda de 400 linhas, primeiro job
do run); padrões seguem os conhecidos (token GitHub, chave AWS,
chave privada, bearer, CPF formatado, atribuição) e e-mail só conta;
ausência absoluta não é afirmada. Ruff e suíte completa conforme
registro no corpo do PR; CI integral na HEAD exata decide.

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

## Correções do revisor independente

Reproduzidas localmente sobre a HEAD despachada e fechadas sem ampliar
escopo: (1) placeholder como substring mascarava valor real
(`abc-true-xyz`, `minhaexamplechave`, `$egredo…` contavam como
mascarados) — agora só valor inteiro, prefixo delimitado, referência
`$VAR`/`${{ secrets.… }}` ou `<…>` mascara; (2) `.zip` aninhado no
artefato não era aberto nem virava lacuna — agora é inspecionado com o
mesmo teto de profundidade e zip ilegível vira lacuna nomeada. O CI
vermelho era Gitleaks `leaks found: 1` no histórico completo: fonte
identificada localmente (gitleaks 8.30.1) no primeiro commit do
produtor deste PR, valor sintético de teste já montado em tempo de
execução na HEAD; fingerprint exato em `.gitleaksignore`, precedente
PRs #502/#507/#605, sem afrouxar regra nem expor valor. VTX-302 segue
parcial nomeada; pendências A2 de Samuel inalteradas.
