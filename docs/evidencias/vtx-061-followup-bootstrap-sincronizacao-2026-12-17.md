# Evidência — VTX-061 follow-up do bootstrap e da sincronização (2026-12-17)

## Origem

Follow-up nomeado pelo revisor do PR #715 (VTX-061, já mesclado, merge
`609272258e03527e8276b170e01890a0c172b117`, que era a main ao despachar
esta produção, reverificada pela API do helper; a main avançou para
`7dce8b7a` com o merge do #712/VTX-058 durante a produção e o pacote foi
sincronizado em união sem reversão, preservando a VTX-058). As variantes abaixo são
do mesmo mecanismo endurecido no #715, foram reproduzidas só com sintético
pelo revisor e não entraram na HEAD mesclada; a correção preparada por ele
foi lida, sondada e validada por este produtor antes de aplicar, sem
reabrir nem duplicar a tarefa (status segue `concluído`).

## Variantes reproduzidas só com sintético

- Sincronização: link simbólico interno em `.vtx/backups/sincronizacao`
  (ou em `.vtx/backups`) fazia o backup das divergências escrever fora dos
  caminhos geridos, dentro de outra pasta do cliente, com código 0.
- Sincronização: arquivo gerido somente leitura derrubava a cópia no meio
  com escrita parcial (para usuário sem privilégio; como root a escrita
  passa apesar do modo, por isso a recusa é pelo modo e pelo acesso
  efetivo). O mesmo vale para diretório pai somente leitura, sondado por
  este produtor.
- Bootstrap: `.envrc`, `.ENV` e `*.env` da árvore de trabalho do template
  vazavam para o projeto gerado. `.npmrc` fica de propósito (pode ser
  configuração legítima de registro) e `*.example` continua ficando.

## Entrega

- `scripts/sincronizar_regras.py`: pré-voo fail-closed também sobre o
  caminho de backup — link simbólico em qualquer componente de
  `.vtx/backups/sincronizacao` (interno ou externo), componente que não é
  diretório ou sem permissão de escrita recusa com código 2 antes de
  qualquer escrita; arquivo gerido, diretório pai e destino sem permissão
  de escrita (modo ou acesso efetivo) também recusam no pré-voo, sem
  escrita parcial. A mensagem do backup externo mudou para a do pré-voo e
  o teste correspondente foi alinhado.
- `scripts/bootstrap_projeto.sh`: a limpeza remove também `.envrc` e
  variantes, caixa alta e `*.env` (busca sem distinção de caixa), mantendo
  `*.example` e `.npmrc`.
- `tests/test_sincronizar_regras.py` e `tests/test_bootstrap_limpeza.py`:
  regressões sintéticas dos três casos e das variantes de caixa, conferindo
  recusa sem escrita e o que fica de propósito.
- `knowledge/templates/projeto.md`: garantias atualizadas.
- Mestre e diário de 2026-12-17 com o follow-up registrado na mesma entrada
  `concluído` da VTX-061, sem apagar histórico; frequência do produtor e do revisor
  registrada (230 registros na união com VTX-058 e VTX-066, ids únicos).
- ROADMAP somente pelo gerador oficial: sem diff esperado, porque status
  efetivo, título e entregável não mudam; paridade conferida no gate de
  qualidade do CI. O gerador não foi executado localmente (sem checkout
  completo nesta rota), declarado.

Correção do revisor independente, reproduzida só com sintético:
destino com escrita mas sem execução (0o222) passava no pré-voo e
derrubaria a cópia para usuário sem privilégio — o destino agora segue a
mesma regra de diretório dos pais geridos e do backup; e backup de
editor/variante com sufixo (`.env~`, `.envrc~`, `prod.env.bak`,
`prod.env.local`) ainda vazava no bootstrap — a limpeza cobre
`*.env.*`/`*.env~`/`*.envrc.*`/`*.envrc~`, mantendo `*.example` e
`.npmrc`. Regressões sintéticas nos mesmos testes.

## Declaração de reuso

Reusados sem duplicar: o pré-voo fail-closed, a lista única `GERIDOS`, a
limpeza de artefato local e os testes já na main (PR #715 e anteriores), a
correção preparada pelo revisor do #715 guardada fora do repositório, o
documento do template e o formato de evidência e de frequência vigentes.
Nenhum documento de conhecimento novo foi criado.

## Limites

Entrega sujeita a CI verde e veredito independente na HEAD final exata;
produtor não revisa nem mescla o próprio PR. Ruff indisponível localmente
e suíte completa só no CI, declarados; localmente rodaram `bash -n`,
compilação dos arquivos alterados e sondagem sintética em raiz mínima
(backup com link interno/externo, arquivo e pai somente leitura e limpeza
de `.envrc`/`.ENV`/`*.env` mantendo `*.example`/`.npmrc`), verdes. Sem A2
executada, custo, publicação, segredo, dado real ou pessoal ou mudança
administrativa; sondagens só com sintético.
