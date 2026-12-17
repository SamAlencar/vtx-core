# VTX-060 — fechamento do template de repositório de projeto (17/12/2026)

## Reverificação do status efetivo

Conferido pela API do helper sobre a main
`9d3781a9ec51b8bda58c559f7a2bcb673f9465fd`, com PRs abertos #707
(VTX-034), #708 (VTX-084) e #709 (VTX-014), não tocados:

- Mestre (`backlog/projeto.yaml`): VTX-060 em `a fazer`, entregável
  `templates/projeto/`, nota de reescopo de 24/11/2026 registrando o
  esqueleto existente e o bloco de história da VTX-034 no PR #96.
- Diários: `backlog/2026-12-11.yaml` registra `em andamento` e depois
  `concluído` — PR #96 mesclado em 11/12/2026 (squash `65d2f4e`,
  CI 22/22). Nenhum outro diário tem entrada da VTX-060, e o diário de
  2026-12-17 não tinha nenhuma.
- `knowledge/ROADMAP.md` não lista a VTX-060: o status efetivo já era
  `concluído` e só o mestre estava defasado.
- `backlog/decisoes.yaml` não tem decisão sobre a VTX-060.

Ou seja: a tarefa já estava concluída de fato; este pacote fecha as
lacunas reais de uso por agentes que restavam na entrada do template e
reconcilia o mestre, sem reabrir escopo de outras frentes (VTX-057/058
regras por assunto, VTX-061 bootstrap/sincronização, VTX-287 instruções
do cliente e VTX-301 contratos condicionais não foram tocados).

## Lacunas reproduzidas (só sintético)

1. **Entrada sem ponteiro operacional.** `docs/instrucoes-de-uso.md` se
   declara "a entrada operacional para a pessoa responsável e para
   agentes sem histórico anterior", mas nem o `README.md` nem o
   `AGENTS.md` do template apontavam para ela; o README também não
   listava perfil, suporte e checklist de encerramento, nem o comando
   local equivalente ao CI. O `AGENTS.md` citava `docs/memoria/` sem
   dizer que quem cria é o bootstrap — numa cópia manual, o agente
   procurava um diretório inexistente.
2. **`.gitignore` sem trava de credencial.** Sondagem com
   `git check-ignore` num repositório sintético: `chave.pem`,
   `CHAVE.PEM`, `id_rsa`, `credentials.json`, `service-account.json`,
   `.aws/credentials` e `.ssh/id_rsa` **não** eram ignorados; só `.env`
   e `.env.*` estavam cobertos. Um `git add .` após gerar uma chave
   local commitava a credencial do cliente, com o hook gitleaks como
   única trava (e ele só existe se instalado).
3. **CI do esqueleto sem teto.** O workflow rodava em push e PR sem
   `timeout-minutes` nem `concurrency`: execução travada consumia o
   teto padrão da plataforma e execuções superadas não eram canceladas.

## Correção

- `templates/projeto/README.md`: "Começar" aponta instruções de uso e
  AGENTS, manda preencher PRD/plano/perfil e trocar o exemplo `hello`,
  e registra o comando local (`python -m unittest discover -s tests -v`
  e `ruff check src tests`); "Estrutura" lista instruções de uso,
  perfil, suporte, checklist e a origem de `docs/memoria/`.
- `templates/projeto/AGENTS.md`: primeiro passo lê as instruções de
  uso; `docs/memoria/` esclarecido como criado pelo bootstrap, com
  instrução de registrar no plano e pedir ao Orquestrador se ausente.
- `templates/projeto/.gitignore`: padrões de chave/credencial com
  classes de caixa (`*.pem`, `*.key`, `*.p12`, `*.pfx`, `*.pkcs12`,
  `*.keystore`, `*.jks`, `id_rsa`, `id_ed25519`, `id_ecdsa`,
  `credentials.json`, `*service-account*.json`, `.aws/`, `.ssh/`) e
  caches locais (`.ruff_cache/`, `.pytest_cache/`, `.coverage`,
  `htmlcov/`), sem negação nova além de `!.env.example`.
- `templates/projeto/.github/workflows/ci.yml`: `timeout-minutes: 10`
  e `concurrency` por ref com `cancel-in-progress: true`, mantendo
  `permissions: contents: read`.
- Esqueleto projeto 1.2.0 → 1.2.1 (`VERSION`,
  `templates/INVENTARIO.json` e `templates/CHANGELOG.md`); projeto já
  gerado não é atualizado automaticamente.
- Teste de contrato novo `tests/test_vtx060_template_projeto.py`
  (7 casos): ponteiros e links relativos existentes no template,
  artefatos/comando no README, padrões do `.gitignore` sem reabertura,
  CI com leitura/teto/cancelamento, versão coerente entre `VERSION`,
  inventário e changelog, e reconciliação mestre/diário/ROADMAP.
- Reconciliação: mestre VTX-060 `a fazer` → `concluído` com nota de
  fechamento; diário de 2026-12-17 com uma entrada `concluído`;
  frequência de acesso do produtor registrada; ROADMAP sem diff
  esperado (a tarefa já não era listada), paridade do gerador no gate
  `qualidade` do CI.

## Verificação

- Sondagem `git check-ignore` repetida com o `.gitignore` novo, só com
  nomes sintéticos: todas as chaves/credenciais acima ignoradas,
  inclusive variantes de caixa (`CHAVE.PEM`, `Credentials.JSON`,
  `cert.PFX`, `loja.JKS`); `.env.example`, `src/hello.py` e
  `docs/plano.md` continuam livres.
- Teste de contrato executado localmente sobre cópia dos arquivos da
  main com as alterações aplicadas (ver PR); ruff indisponível neste
  ambiente e suíte completa só no CI — declarado, sem afirmar o que
  não rodou. O CI integral do PR confere na HEAD exata e o veredito é
  do revisor independente; produtor não revisa nem mescla o próprio PR.

## Declaração de reuso

Reaproveitados, sem duplicar: o esqueleto `templates/projeto/` 1.2.0 e
o bloco de história da VTX-034 (PR #96), o padrão de `.gitignore` de
credenciais do esqueleto app-expo 1.0.1 (VTX-203) com classes de caixa,
o inventário/changelog de templates, o teste de histórias
`tests/test_template_projeto_historias.py` como modelo de contrato e o
formato de evidência com declaração de reuso dos fechamentos recentes.
Nenhum arquivo novo de template foi criado; só ponteiros, padrões,
teto de CI, versão e registro. Sem A2 executada, custo, publicação,
segredo, dado real ou pessoal ou mudança administrativa; só sintético.

## Correção do revisor independente (2026-12-17)

Sondagem sintética com `git check-ignore` sobre a HEAD do produtor
reproduziu variantes do mesmo mecanismo ainda livres: caixa cheia
(`ID_RSA`, `CREDENTIALS.JSON`, `SERVICE-ACCOUNT.JSON`,
`.AWS/credentials`), chaves `id_ed25519_sk`/`id_ecdsa_sk`/`id_dsa`,
`*.ppk`, `*.p8`, `*.keytab`, `*.kdbx`, `.netrc`, `.pypirc`, `.envrc`,
`auth.json`, `token.json`, `credentials.yaml`, `service-account.yaml`,
`secrets.json`, `kubeconfig`/`*.kubeconfig`, `terraform.tfstate` e
`*.tfvars`. Correção no mesmo `.gitignore` (classes de caixa em cada
letra, reaproveitando os padrões do app-expo 1.0.1) e contrato ancorado:
ponteiro como link Markdown, link relativo dentro do template
(sem `..` nem caminho absoluto), conjunto exato de padrões sem negação além de
`!.env.example`, CI sem `write`/`write-all`/`pull_request_target` e com
teto/cancelamento fora de comentário, mestre/diário com uma entrada e
status ancorado. `.env.example`, código e documentação
(`credentials.md`) continuam livres, conferido na mesma sondagem.
