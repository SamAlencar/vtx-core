# Ambiente dos agentes de nuvem

> Processos · VTX-062 · Revisado em 2026-12-17
> Configuração: `.cursor/environment.json` (núcleo),
> `templates/web-next/.cursor/environment.json` (template de produto) e
> `.cursor/environment.json` do med-hub (produto real), validadas por
> `scripts/validar_ambiente_nuvem.py` (perfis `vtx-core`, `web-next` e
> `med-hub`) e `tests/test_ambiente_nuvem.py`.

## 1. O que está configurado

O ambiente de nuvem do vtx-core segue o schema oficial do Cursor
(<https://www.cursor.com/schemas/environment.schema.json>, conferido em
2026-12-16) com a política mínima deste repositório:

| Campo | Valor | Por quê |
|---|---|---|
| `baseInstall` | `uv==0.10.0` via pip do usuário | Mesma versão do CI; muda raramente |
| `install` | `uv sync --locked --extra dev` + smoke test | Idempotente; só o lockfile decide versões |
| `disableAllMcpServers` | `true` | MCP vazio por decisão registrada (VTX-282) |
| `egressMode` | `network_settings_only` | Só domínios requeridos do provedor + a lista abaixo |
| `egressAllowlist` | `pypi.org`, `files.pythonhosted.org` | Só os índices que o `uv sync` usa |
| `enable_testing` | `false` | Sem computer use no núcleo |
| `terminals`/`ports` | ausentes | O núcleo não mantém processo longo |

Pré-condição da imagem base: Python 3.12 ou superior já presente (o
`pyproject.toml` exige `>=3.12`). Se a imagem não trouxer, o `install`
falha fechado em vez de baixar interpretador de origem fora da lista de
egress — a correção é trocar a imagem base, não abrir a rede.

### Perfil de produto (`web-next`, base do med-hub)

O template `templates/web-next/.cursor/environment.json` replica o padrão
para o produto Node, validado com `--perfil web-next`:

| Campo | Valor | Por quê |
|---|---|---|
| `baseInstall` | confere Node 24 (`test` fail-closed) | `engines` 24.x e `.nvmrc` 24 do template |
| `install` | `npm ci && npm run typecheck && npm test` | Idempotente, só o lockfile decide versões |
| `disableAllMcpServers` | `true` | MCP vazio (VTX-282), igual ao núcleo |
| `egressAllowlist` | só `registry.npmjs.org` | Único índice que o `npm ci` usa |
| `enable_testing`/`terminals`/`ports` | `false`/ausentes | Sem computer use nem processo longo |

Pré-condição da imagem base: Node 24 já presente; sem ele o
`baseInstall` falha fechado em vez de baixar runtime fora da lista de
egress — a correção é trocar a imagem, não abrir a rede. O e2e com
Playwright fica fora do `install` de propósito: ele baixa navegador de
domínio fora da lista, então segue provado no CI do GitHub, não no
ambiente de nuvem. Rodada de 2026-12-17: a cópia do template com o
`name` do produto (`4medco-med-hub`) foi entregue ao repositório do
med-hub por PR revisado (SamAlencar/4medco-med-hub PR #7, com contrato
em `tests/unit/ambiente-nuvem.test.ts` e documento
`docs/ambiente-agentes-nuvem.md` lá), validada aqui pelo perfil
`med-hub` do validador — mesmo `install`/egress do template, só o
`name` muda, e perfil trocado falha fechado.

## 2. Segredos: só pelo nome, nunca pelo valor

- Nenhum segredo entra em `environment.json`, em comando de
  `baseInstall`/`install`/`start` ou neste documento. O validador recusa
  token, chave, credencial em URL e atribuição de segredo em comando,
  sem ecoar o valor recusado.
- Se uma tarefa futura precisar de credencial, ela é cadastrada no cofre
  do provedor do ambiente e referenciada somente pelo nome da variável;
  o valor nunca passa por chat, PR ou arquivo do repositório. Cadastrar
  conta ou segredo novo é decisão do Samuel (A2), fora deste pacote.
- O ambiente atual não precisa de segredo algum: instalar dependências
  travadas e rodar a suíte é operação sem credencial.
- A leitura do arquivo pelo validador é estrita (rodada de
  2026-12-17, parcial nomeada mantida): arquivo regular de até 64 KiB,
  UTF-8 válido, sem chave duplicada em nenhum objeto e sem constante
  não JSON (`NaN`/`Infinity`), para nenhum parser ler um valor
  diferente do validado — por exemplo, `disableAllMcpServers` ou
  `install` repetidos com o primeiro valor divergente. Erro de leitura
  não ecoa o caminho informado nem o valor recusado.

## 3. Permissões do agente de nuvem

- Um agente, uma issue, um papel (WIP = 1), como na
  [orquestração](orquestracao-cursor.md): branch própria, PR com o pacote
  inteiro e revisor distinto com veredito na HEAD exata e CI verde.
- O agente não mescla o próprio PR, não faz push na `main` e não altera
  configuração administrativa, visibilidade ou billing. O validador
  recusa `git push` e `gh pr merge` nos comandos do ambiente.
- Rede só para os domínios requeridos do provedor e os índices de
  pacotes da lista; qualquer domínio novo
  exige justificativa na tarefa e entra pela lista, nunca por
  `allow_all`.
- MCP de usuário/time continua desligado neste ambiente até decisão
  contrária do Samuel na VTX-282 (os MCP embutidos do próprio Cursor
  não são restringidos pelo schema); servidor de usuário ou time não
  é herdado.

## 4. Protocolo do PR verde sem intervenção

Critério de aceite original da VTX-062: um agente de nuvem abre um PR
verde no repositório do med-hub sem intervenção. O que este repositório
entrega é a metade que depende dele; a prova real segue o protocolo:

1. O `environment.json` do produto entra no repositório do med-hub
   por PR revisado (entregue em 2026-12-17, PR #7 de lá) e Samuel cria
   o ambiente na conta Cursor dele apontando para esse arquivo,
   confirmando imagem base com Node 24. Criar conta/ambiente e qualquer
   segredo é dele (A2); nenhum agente faz isso por ele.
2. Despacha uma tarefa pequena e fechável, com aceite completo, sem
   segredo e sem decisão A2 embutida.
3. O agente instala pelo lockfile, produz, roda ruff e a suíte e abre o
   PR; ninguém intervém no meio.
4. Registra-se no diário: PR, HEAD, CI verde, tempo e qualquer
   intervenção que tenha sido necessária. Só com esse registro a
   VTX-062 fecha; até lá ela permanece em andamento com este limite
   nomeado. O piloto no editor do Samuel é a VTX-279, tarefa separada.

## 5. Checklist (agente)

- [ ] Não editar `environment.json` sem rodar o validador e o teste.
- [ ] Não adicionar domínio de egress, MCP, porta ou terminal sem
      justificativa registrada na tarefa.
- [ ] Não embutir segredo em comando; referenciar só pelo nome.
- [ ] PR com pacote inteiro; quem mescla é o revisor distinto.
- [ ] Sem chave duplicada nem constante não JSON no `environment.json`;
      conferir pela CLI do validador, não só por leitura visual.

O contrato deste documento recusa também sinônimo, inglês, hífen
Unicode, homóglifo e letra espaçada das cláusulas contrárias à
política acima, sem bloquear a prosa negada ou futura legítima.
