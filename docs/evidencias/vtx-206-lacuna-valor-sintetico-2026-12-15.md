# VTX-206 — lacuna real: valor sintético de teste em formato de credencial

Data: 15/12/2026 (lacuna observada), fechamento em 16/12/2026
Entregável: `AGENTS.md` + `.cursor/rules/papeis/execucao.mdc`
Base: main `28e0c9ce50bbc80ae523692afe6cace0282da129` (pós-#504/VTX-248, 81 pendentes; escolha registrada sobre `9d86414f` e pacote reaplicado antes do push)

## Aceite

Enriquecer `AGENTS.md` e as regras por papel somente quando o uso real
mostrar lacuna, sem recriar uma terceira camada: uma lacuna observada em
projeto real vira ajuste pontual nas regras já existentes, com teste de
caminhos se couber; VTX-053 a VTX-056 permanecem canceladas.

## Lacuna observada

Na operação real de 15/12/2026, dois testes precisaram de valor com cara
de credencial e o escreveram como literal no código:

| Origem | Regra do gitleaks | Efeito |
|---|---|---|
| PR #502 (VTX-293), commit `77af4c40` | `generic-api-key` | `qualidade`/`ci-required` vermelhos em PRs alheios |
| PR #507 (VTX-139), commit `9127925d` | `curl-auth-header` | idem, inclusive em HEADs limpas |

O job `qualidade` roda o gitleaks sobre o histórico de todas as refs
(checkout com profundidade total), então o falso positivo de uma branch
derruba o CI de quem não tocou na área. A saída aplicada foi fingerprint
exato e justificado no `.gitleaksignore`, sem afrouxar regra — registro
que já está na main e que cita os dois casos.

As regras vigentes não preveniam a repetição: `AGENTS.md` (Conduta) e
`.cursor/rules/papeis/execucao.mdc` só diziam "sem segredo" / "segredo
não entra no código", sem distinguir valor sintético de teste nem
orientar como escrevê-lo.

## Ajuste pontual (sem terceira camada)

- `AGENTS.md`, Conduta: valor sintético de teste também não entra como
  literal em formato de credencial (cabeçalho de autorização, chave ou
  token); monta-se em tempo de execução, porque o scanner varre todas
  as refs e um falso positivo derruba o CI de PRs alheios.
- `.cursor/rules/papeis/execucao.mdc`: teste que precisa de valor com
  cara de credencial monta o valor em tempo de execução (concatenação
  de fragmentos ou variável de ambiente de teste), nunca como literal;
  fingerprint em `.gitleaksignore` é só para falso positivo histórico
  já commitado, exato e justificado, sem afrouxar regra.

Nenhum arquivo novo de regra, nenhum `alwaysApply` novo: o ajuste ficou
nas duas camadas que já existiam, como pede o aceite.

## Verificação automatizada

`tests/test_agents_md.py` ganhou dois testes de contrato:

- a regra da lacuna está presente no `AGENTS.md` e na regra de execução,
  com ponteiro para esta evidência, e a evidência existe;
- VTX-053, VTX-054, VTX-055 e VTX-056 permanecem `cancelado` no mestre
  `backlog/projeto.yaml`.

Os testes de caminhos já existentes continuam cobrindo os ponteiros
citados no `AGENTS.md` e nas regras por papel. Testes e ruff rodam no CI
deste PR; o produtor operou só pela API, sem executar código de clone
local.

## Limites fora do aceite

- Os dois fingerprints históricos seguem no `.gitleaksignore` até a
  varredura histórica da VTX-252 decidir o tratamento do histórico; esta
  tarefa não afrouxa nem remove regra alguma.
- A regra nova é orientação de escrita para agentes; quem impõe é o
  gitleaks no CI, que já existia.
- Nenhum segredo real, conta nova, custo, dado pessoal, publicação ou
  A2 neste fechamento. Produtor não mescla.
