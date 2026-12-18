# VTX-097 — identidade unicode e referência exata no catálogo

Data: 2026-12-18
Base `vtx-core` ao despachar: `e7442da77c26510785c4f0ab4fa1aef4e4e47fc5`
Base `vtx-core` da reconciliação: `d3b58b81795f24abf4a660f88fc1b4c67a11e30e`
Base `vtx-acompanhamento`: `175ad37f6d18cc4893e0062f88ee41782bbcc2f5`

## Reverificação

Na `main` ao despachar, a VTX-097 está `em andamento`, entregável
`vtx-acompanhamento/gerador/`, depende da VTX-094, uma entrada no
mestre, diário de 2026-12-17 com uma entrada `em andamento` e
ROADMAP listando a tarefa entre as pendentes. Sem PR aberto da
VTX-097 nos dois repositórios ao despachar. A inclusão operacional
de clientes segue bloqueada pela VTX-094 (semana de uso real e
decisão continuar/pivotar, dono Samuel). VTX-097 segue parcial
nomeada, não concluída; ROADMAP sem diff (status e dependência não
mudam, paridade no gate qualidade).

## Restante executável entregue

Sondagem adversarial só com sintético reproduziu variantes do mesmo
mecanismo de identidade fora da HEAD mesclada do
`vtx-acompanhamento` PR #27: apelido aceitava domínio com ponto
unicode ou fullwidth (`cliente。exemplo。com`,
`cliente．exemplo．com`, `cliente․exemplo․com`,
`www。exemplo。com`) e contato com arroba fullwidth de rótulo único;
apelido fullwidth (`Ａurora`) coexistia com o comum (`Aurora`); id
de tarefa/fase/dependência/diário fullwidth ou com homóglifo
cirílico escapava da duplicidade sem caixa, da auto-dependência e do
id duplicado do diário; entrada de diário com id em caixa divergente
ou desconhecido era ignorada em silêncio pela consolidação
canônica; status em NFD seria coagido para `a fazer` pela
biblioteca canônica, mascarando `concluído`; e `depende_de`
inexistente ou em caixa divergente passava como elo quebrado.

Correção no mesmo `gerador/gerar.py` do `vtx-acompanhamento` PR #28
(branch `vtx-097-identidade-unicode-catalogo`, HEAD
`436c0aa881813435f98e41f1da77235958ddf83f` sobre a main `175ad37f`
daquele repositório, CI 2/2 verde nessa HEAD exata incluindo
`preview-and-generator-tests`, aguardando revisão independente):
apelido conferido em cópia de detecção NFKC com ponto
ideográfico/meio-largo convertido em ponto comum, duplicidade de
apelido em NFKC, id canônico ASCII, status na grafia canônica,
diário citando id do mestre na grafia exata e `depende_de` do
snapshot existente na grafia exata — sem sobrebloquear apelido com
versão (`Aurora 2.0`) nem dependência/status legítimos. HEAD inicial
`6ed6a228` ficou vermelha em `preview-and-generator-tests` porque a
exigência de `depende_de` existente também valia para o documento
base, cuja fixture admite dependência externa ao recorte; correção
do produtor restringiu a exigência ao snapshot do catálogo e a HEAD
acima ficou verde. Regra em `gerador/README.md` e evidência completa
naquele repositório em
`docs/evidencias/vtx-097-identidade-unicode-catalogo-2026-12-18.md`.

## Testes

- Uma regressão sintética nova em `tests/test_gerador_projetos.py`
  do `vtx-acompanhamento`.
- Local: suíte `test_gerador_projetos` verde (25 testes) com a
  biblioteca canônica; as tarefas e fases reais da `main` passam na
  sanitização estrita e o snapshot parcial real (mestre e diários de
  2026-12-17/18) passa na validação nova, sem sobrebloqueio.
- Ruff indisponível local (declarado); o CI dos PRs é a evidência
  integral na HEAD exata.

## Frequência de acesso e reuso

Uma linha do produtor acrescentada a
`registro/frequencia-acesso/2026-12.jsonl` neste PR (276 registros,
ids únicos).
**Reuso:** biblioteca canônica `backlog_lib.carregar()`/`ler_yaml()`,
allowlist e sanitização existentes do gerador, fixture sintética
`demo-org/*`, testes `unittest` e workflows existentes. Skills,
bibliotecas, dependências e serviços novos: nenhum.

## Parcial nomeada

**VTX-094 — uso real por uma semana e decisão continuar/pivotar.**
Dono: Samuel. Sem A2 executada, custo, publicação, segredo, dado
real ou pessoal de cliente, ou mudança administrativa; só sintético.
Produtor não revisa nem mescla o próprio PR.
