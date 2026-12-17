# Evidência — VTX-091: fonte operacional de atividade e handoffs

Data: 2026-12-17. Produtor: subagente de Devi, área disjunta
(VTX-091); PRs abertos conferidos antes de escrever, sem duplicação.
Estado reivindicado: **parcial nomeada** (não concluída). Sem A2
executada, custo, publicação, segredo, dado real/pessoal ou mudança
administrativa. Produtor não mescla nem revisa o próprio PR.

## Aceite e estado anterior

Backlog mestre: VTX-091, "Interface web: atividade dos agentes e
handoffs", fase F11, entregável `vtx-acompanhamento/web/`, depende de
VTX-096, status `em andamento`. Parcial anterior (2026-12-16): linha
do tempo somente com fixture sintética mesclada no
`vtx-acompanhamento` (PR #11); faltavam a VTX-096 (Access/Cloudflare,
ambiente protegido e publicação, dono Samuel) e a fonte operacional
real de eventos/handoffs com contrato de registro.

## Entrega desta rodada

Implementação no `SamAlencar/vtx-acompanhamento` PR #17, branch
`vtx-091-fonte-operacional`, HEAD do produtor
`0962c41f14ebbbacef054e4cdfd0c2a43be9ad2a` sobre a main `0a030542`,
CI `preview-and-generator-tests` **success** nessa HEAD exata (run
49997222976), aguardando revisão independente (produtor não mescla):

- `gerador/atividade.py`: eventos `status_registrado` derivados dos
  diários do backlog consolidados pela `backlog_lib` canônica —
  allowlist de campos, notas livres fora, data com granularidade de
  dia sem hora inventada, status fora do enum vira `null` contado na
  cobertura, tarefa repetida no mesmo diário com sufixo
  determinístico.
- Handoffs somente por payload declarado no contrato
  `knowledge/processos/handoff.schema.json` deste repositório
  (schema_version 1, campos estritos espelhados), embrulhado em
  `{id, data, projeto, payload}` e fornecido com `--handoffs-json`;
  sem arquivo, `cobertura.handoffs_estado: nao_fornecidos` — ausência
  de fonte nunca vira zero handoffs e nenhum handoff é inferido de
  diário ou PR.
- Seção `atividade` no JSON privado e por repositório no catálogo
  VTX-097; validação fail-closed (campo desconhecido, enum fora do
  contrato, id duplicado e segredo conhecido recusam a fonte
  inteira; dado pessoal conhecido é redigido), reaproveitando os
  padrões do gerador VTX-089.
- Contrato `docs/contrato-atividade-handoffs.md`, exemplo
  exclusivamente sintético `gerador/handoffs.synthetic.json`,
  evidência naquele repositório e ponteiros atualizados.

## Verificação

- Acompanhamento: 10 testes novos em `tests/test_atividade.py`;
  suíte completa local 101/101 testes Python (91 anteriores + 10),
  `node --check` dos arquivos do CI e testes Node existentes verdes;
  CI do PR #17 verde na HEAD exata acima.
- Ensaio somente-leitura sobre cópia local do mestre e do diário de
  2026-12-17: JSON privado gerado fora da árvore com 23 eventos
  derivados e 0 registros sem status válido; nenhum dado real foi
  versionado em nenhum dos dois repositórios.
- Ruff não está instalado no ambiente do produtor e não foi
  executado localmente (declarado); a suíte completa deste
  repositório roda no CI do PR de reconciliação.
- Reconciliação aqui: mestre `em andamento` preservado com nota da
  parcial, diário de 2026-12-17 uma entrada, teste de contrato
  `tests/test_vtx091_fonte_operacional.py`, registro de frequência do
  produtor e ROADMAP sem diff esperado (status, título e entregável
  inalterados; paridade do gerador a conferir na revisão).

## Declaração de reuso

Reutilizados: `scripts/backlog_lib.py` canônica e o gerador privado
VTX-089/VTX-097 do acompanhamento (padrões de segredo/dado pessoal,
gravação fora da árvore com permissão restrita); contrato de handoff
deste repositório (`knowledge/processos/handoff.md`,
`handoff.schema.json`, `scripts/validar_handoff.py`) como schema
espelhado; tela e fixture sintética da VTX-091 (PR #11) sem mudança
de comportamento; padrão de contrato/evidência/reconciliação das
VTX-092, VTX-093 e VTX-094. Skills: nenhuma instalada ou executada;
nenhuma biblioteca, serviço ou ferramenta externa nova.

## Limites nomeados

- **VTX-096** (Access/Cloudflare, ambiente protegido, publicação e
  teste negativo sem login): dono Samuel; nada foi publicado nem
  configurado, e a tela continua exibindo só a fixture sintética.
- **Alimentação com dado real atrás do Access:** gerar o JSON
  privado a partir dos diários e dos payloads declarados e servi-lo
  na interface protegida depende da VTX-096; quem transfere trabalho
  continua validando o payload com `scripts/validar_handoff.py`
  antes de transferir.
