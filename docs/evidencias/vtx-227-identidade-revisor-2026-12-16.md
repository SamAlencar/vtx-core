# VTX-227 — mecanismo de identidade do revisor no portão de merge (parcial nomeada)

Data: 2026-12-16. Base/main: `2d463b29ada6e821f5ee67a28e44bcee761129f0`
(70 tarefas pendentes na largada; nenhum PR aberto da VTX-227).

## Aceite do mestre

Dar ao revisor uma identidade própria (conta GitHub ou GitHub App) e fazer
`scripts/mesclar_pr.sh` aceitar o veredito só dessa identidade. Aceite
testável: comentário no formato de veredito publicado por outra identidade
é recusado; o veredito da identidade do revisor na HEAD exata é aceito.

## O que esta entrega prova

- `scripts/mesclar_pr.sh` lê a allowlist `VTX_REVISOR_LOGINS` do ambiente
  (logins separados por vírgula, caixa-insensível, sufixo `[bot]` de
  GitHub App aceito). Configuração é do ambiente, nunca inferida do
  comentário.
- Com a allowlist configurada, só conta veredito de login listado e
  distinto do autor do PR. Veredito de outra identidade é recusado com
  mensagem nomeada; o autor listado por engano continua recusado;
  veredito de outra identidade não sobrescreve o do revisor; login
  inválido ou allowlist vazia recusam em vez de serem ignorados.
- Sem a variável, o script avisa explicitamente no stderr que vale a
  fase atual sem identidade GitHub distinta (mesma conta, sessão
  revisora distinta) e mantém o portão anterior — nunca em silêncio.
- O login do revisor aceito é registrado na saída do portão.
- Documentação alinhada: `knowledge/processos/porta-para-producao.md` e
  `AGENTS.md` descrevem o mecanismo, a ativação e o limite.

## Evidência executada

- `python3 -m unittest discover -s tests -p 'test_mesclar_pr.py'`:
  22 testes, OK (6 novos de identidade: outra identidade recusada, autor
  na allowlist recusado, identidade do revisor — incluindo `[bot]` e
  caixa alta — aceita e registrada, outra identidade não sobrescreve,
  login inválido recusado, sem allowlist avisa a fase atual). Stub de
  `gh` no PATH, sem rede e sem conta real.
- `bash -n scripts/mesclar_pr.sh`: OK.
- Ruff não estava disponível no ambiente local do produtor; lint fica
  para o CI na HEAD exata do PR.

## Limite nomeado — por que segue parcial

Nenhuma conta GitHub ou GitHub App do revisor foi criada e nenhuma
variável foi configurada em ambiente real: isso é decisão A2/conta de
Samuel. Sem essa ativação, o portão ainda opera na fase atual (com
aviso), então a VTX-227 permanece `em andamento` (parcial nomeada), não
concluída. Fechamento exige: Samuel criar/configurar a identidade do
revisor, definir `VTX_REVISOR_LOGINS` no ambiente do verificador e uma
evidência real de veredito aceito dessa identidade e de outra recusada.

Sem A2 novo, custo, conta nova, segredo, dado pessoal, publicação ou
deploy. Produtor não mescla o próprio PR; merge só após CI verde e
veredito independente na HEAD final exata.
