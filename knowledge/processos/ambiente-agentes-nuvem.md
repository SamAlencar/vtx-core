# Ambiente dos agentes de nuvem

> Processos · VTX-062 · Revisado em 2026-12-16
> Configuração: `.cursor/environment.json`, validada por
> `scripts/validar_ambiente_nuvem.py` e `tests/test_ambiente_nuvem.py`.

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

1. Samuel cria o ambiente na conta Cursor dele apontando para o
   `environment.json` do repositório do produto (o do med-hub replica
   este padrão trocando o `install` pelo do template do produto).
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
