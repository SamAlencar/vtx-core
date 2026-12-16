# Exemplo ponta a ponta de agente rodando — VTX-183

Exemplo de onboarding da VTX: um agente simples, com **uma ferramenta**,
rodando de ponta a ponta só com o SOP e os padrões do repositório. É um
sandbox interno de exemplo (prefixo `sandbox-` da política de isolamento
VTX-175, como `sandbox-trail-code/`), não código de cliente: dados 100% sintéticos, sem rede, sem modelo externo, sem custo e
sem segredo.

## Para o agente novo (métrica de onboarding)

Cronometre do início da leitura deste README até a homologação verde e
registre o tempo no diário da tarefa em que usar o exemplo. Esse tempo é a
métrica de onboarding da VTX-183; a homologação em si roda em milissegundos
(o comando imprime o tempo medido).

## Pré-requisitos

- Python 3.12+ (só biblioteca padrão; nada para instalar).
- Nenhuma credencial, conta ou serviço externo.

## Homologação local gratuita (um comando)

```bash
python3 projects/sandbox-exemplo-agente/homologacao.py
```

Roda a eval completa, uma execução de exemplo e a validação do log de
custo, e sai com código não zero se algo divergir. É o mesmo caminho que o
CI exercita pelos testes em `tests/test_exemplo_agente.py`. Publicar em
hospedagem externa é decisão A2 do Samuel e não faz parte deste exemplo.

## Rodar o agente

```bash
python3 projects/sandbox-exemplo-agente/agente_exemplo.py "quais tarefas estão em andamento?"
python3 projects/sandbox-exemplo-agente/agente_exemplo.py "tarefas a fazer da área dados" --log /tmp/log.jsonl
python3 projects/sandbox-exemplo-agente/avaliacao.py
```

## Como funciona

| Peça | Papel |
|---|---|
| `agente_exemplo.py` | Agente determinístico: interpreta o pedido, chama a única ferramenta e responde. Pedido fora de escopo é recusado sem chamar a ferramenta (fail-closed). |
| `consultar_tarefas` (em `agente_exemplo.py`) | A única ferramenta: filtra a lista sintética por status/área, ordenada por prioridade. |
| `dados/tarefas-sinteticas.json` | Fixture sintética validada na leitura (campos e tipos, status do vocabulário do backlog, ids únicos). |
| `avaliacao.py` | Eval mínima com portão (VTX-178): 6 casos com resultado esperado, incluindo a recusa fora de escopo. |
| Log JSONL (`--log`) | Log estruturado por execução (VTX-179): início, chamada de ferramenta, fim com tokens aproximados (caracteres/4), `custo_usd: 0.0` com o motivo e duração medida. |
| `homologacao.py` | Homologação local gratuita em um comando, com tempo medido. |

## Relação com o SOP e os templates

- Fluxo entre agentes e revisão: `knowledge/processos/fluxo-entre-agentes.md`.
- Harness de referência (VTX-177), evals com portão no CI (VTX-178) e log
  de custo por execução (VTX-179) são as peças que este exemplo compõe em
  miniatura, sem duplicar as implementações de produto dos templates.
- Bootstrap de projeto de cliente (VTX-170): este exemplo pode ser gerado
  como repositório próprio pelo bootstrap quando um projeto real pedir;
  aqui ele fica como sandbox de exemplo, sem dado nem código de cliente.

## Limites (o que o exemplo não prova)

- Não é um LLM: a interpretação é por palavras-chave, de propósito, para o
  ciclo ferramenta/resposta/log ficar inspecionável sem custo nem rede.
- Não prova uso em editor (Cursor/VS Code), que é o piloto VTX-279, nem
  deploy publicado, que exige A2.
- Tokens são aproximados (caracteres/4) e o custo é zero porque a execução
  é local; com modelo externo, o log deve registrar o custo real medido.
