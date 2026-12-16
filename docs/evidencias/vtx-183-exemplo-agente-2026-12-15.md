# Evidência de fechamento — VTX-183 (2026-12-15)

## Aceite original (mestre)

> Agente simples com 1 ferramenta, eval, log de custo e deploy em
> homologação gratuita, seguindo só o SOP e os templates. O tempo gasto é
> métrica de onboarding. Pode ser repositório gerado pelo bootstrap.

Dependências VTX-170 (bootstrap), VTX-177 (harness), VTX-178 (evals com
portão) e VTX-179 (log de custo) já estavam concluídas na base.

## O que foi entregue

`projects/sandbox-exemplo-agente/` (sandbox interno de exemplo, prefixo
`sandbox-` da política de isolamento VTX-175; sem código nem dado de
cliente). O entregável original citava `projects/exemplo-agente/`; o
prefixo é a forma que a política permite para código em `projects/`:

- `agente_exemplo.py` — agente determinístico com uma única ferramenta,
  `consultar_tarefas`, sobre fixture 100% sintética validada na leitura;
  pedido fora de escopo é recusado sem chamar a ferramenta (fail-closed).
- `avaliacao.py` — eval mínima com portão: 6 casos com resultado esperado
  (status, área, combinação, vazio e recusa), saída não zero em divergência.
- Log estruturado JSONL por execução: início, chamada de ferramenta e fim
  com tokens aproximados (caracteres/4), `custo_usd: 0.0` com motivo
  (execução local, sem modelo externo) e duração medida.
- `homologacao.py` — homologação local gratuita em um comando (eval +
  execução + validação do log), com tempo total medido; o CI exercita o
  mesmo caminho por `tests/test_exemplo_agente.py`.
- `README.md` — onboarding do agente novo, com a métrica de tempo (da
  leitura do README à homologação verde) e os limites do exemplo.

## Execução medida (produtor, 2026-12-15)

```text
$ python3 projects/sandbox-exemplo-agente/homologacao.py
eval: 6/6 casos aprovados
execução de exemplo: 1 tarefa(s) encontrada(s):
log JSONL: eventos=['inicio', 'ferramenta', 'fim'] custo_usd=0.0
homologação local: OK em 3.452 ms

$ python3 -m unittest discover -s tests -p 'test_exemplo_agente.py'
Ran 9 tests in 0.002s — OK
```

Tempo de parede do comando de homologação: 0,091 s. O tempo de onboarding
de um agente novo é medido pelo próprio agente seguindo o README; esta
execução registra o tempo da homologação em si, sem inventar tempo humano.

## Limites nomeados (fora do aceite ou dependentes de decisão)

- Homologação é local e gratuita; publicar em hospedagem externa é decisão
  A2 do Samuel e não foi executada. Gerar repositório próprio pelo
  bootstrap (VTX-170) fica para quando um projeto real pedir.
- Não é um LLM (interpretação por palavras-chave, de propósito) e não prova
  uso em editor: o piloto real no Cursor/VS Code é a VTX-279.
- Tokens aproximados e custo zero valem para a execução local; com modelo
  externo, o log deve registrar o custo real medido (VTX-179/VTX-149).

Sem custo, conta nova, segredo, dado pessoal, publicação ou A2 executada.
