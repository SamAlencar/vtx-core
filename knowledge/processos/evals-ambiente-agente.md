# Evals de ambiente com agente e contexto limitados (VTX-275)

Medir se cartão de partida, pacote de contexto, INDEX roteável e golden
paths melhoram o ponto de partida de um agente com contexto limitado, com
e sem os artefatos, sem inventar resultado. Este documento é o registro
canônico; `knowledge/engenharia/evals-de-ambiente.md` é só ponteiro.

## Método: ablação determinística

`python scripts/evals_ambiente.py` (somente leitura; `--json` para saída
estruturada) monta, para três tarefas reais do backlog (VTX-263, VTX-264 e
VTX-271), quatro condições de contexto inicial:

1. `sem_artefatos`: `AGENTS.md` + `backlog/projeto.yaml` inteiros.
2. `cartao_pacote`: cartão de partida + pacote gerado por
   `scripts/pacote_contexto.py`.
3. `cartao_pacote_index`: condição 2 + `knowledge/INDEX.md` inteiro.
4. `cartao_pacote_golden`: condição 2 +
   `knowledge/engenharia/golden-paths.md` inteiro.

## Critérios definidos

- **Sucesso (proxy, não execução real):** cobertura 5/5 dos sinais
  obrigatórios — aceite, papel, verificação, A2 e revisão independente —
  com contexto inicial de até 8.000 bytes.
- **Tokens:** bytes UTF-8 como teto conservador (em tokenizadores
  byte-level, tokens nunca excedem bytes). Tokens reais: não medidos.
- **Ferramentas:** arquivos abertos até o contexto inicial completo.
- **Retrabalho:** efeito dos artefatos não medido neste ensaio. O registro
  por PR da VTX-254 (concluída na `main` após a base desta medição) traz a
  linha de base geral de 3,70 commits/PR, mas não separa os casos por
  condição de contexto inicial; sem essa separação, nenhum efeito sobre
  retrabalho é afirmado.
- **Violações de governança:** sinal ausente no contexto inicial é risco
  detectável, não violação ocorrida. Violações ocorridas: não medidas.
- **Golden paths:** a VTX-268 está `a fazer` na base; só o documento atual
  de golden paths foi medido, não os cinco exemplos planejados.

## Linha de base registrada

Base `cf434ab2`, 2026-12-15, bytes UTF-8 medidos dos arquivos e tetos dos
geradores (registro completo em `evals-ambiente-registro.json`):

| Artefato | Bytes |
|---|---:|
| `AGENTS.md` | 4.176 |
| `backlog/projeto.yaml` | 220.436 |
| `knowledge/INDEX.md` | 44.869 |
| `knowledge/roteamento.json` | 42.714 |
| `knowledge/processos/cartao-de-partida.md` | 1.634 |
| `knowledge/engenharia/golden-paths.md` | 4.471 |
| Sem artefatos (AGENTS + backlog) | 224.612 |
| Cartão + pacote (teto: cartão + 6.000 do pacote) | 7.634 |

A condição sem artefatos também cobre 5/5 sinais, mas custa pelo menos
29 vezes o teto de cartão+pacote. INDEX inteiro e golden paths inteiro
não acrescentam nenhum sinal exclusivo sobre cartão+pacote: custam
44.869 e 4.471 bytes a mais por zero cobertura adicional.

## Decisão pela medição (melhoria e remoção)

- **Mantido como padrão:** cartão de partida + pacote de contexto é o
  contexto inicial do agente limitado.
- **Remoção decidida pela medição:** `knowledge/INDEX.md` inteiro e
  `knowledge/engenharia/golden-paths.md` inteiro ficam
  fora do contexto inicial padrão. Ambos ficam sob demanda: abrir só o trecho roteado pela intenção, nunca o arquivo
  inteiro na partida. A regra entrou no cartão de partida neste mesmo
  pacote, e o documento antigo de evals virou ponteiro para este, sem
  duplicar cenários.
- **Regra para repetir:** artefato que não traz sinal exclusivo e aumenta
  bytes sai do contexto inicial padrão; artefato novo só entra se elevar
  cobertura dentro do orçamento de 8.000 bytes. Falha de eval vira tarefa
  no backlog, não ajuste silencioso de prompt.

## Limites nomeados

Este ensaio mede o ponto de partida, não o desfecho: sucesso real,
tokens reais, efeito sobre retrabalho e violações ocorridas seguem não
medidos. A VTX-254 já está concluída na `main`, mas o registro dela não
separa retrabalho por condição de contexto; os golden paths da VTX-268
seguem `a fazer`. Quando houver separação por condição e os cinco golden
paths, repetir a ablação e registrar a nova linha de base sem apagar
esta.
