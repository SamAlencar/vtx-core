# Testes de integração ponta a ponta da operação reproduzível

VTX-295. O harness em `tests/integration/` compõe a operação inteira num
cenário limpo e reproduzível em CI, reutilizando os scripts e os golden
paths existentes. Ele não duplica os testes unitários de cada script nem
copia os artefatos de [golden paths](golden-paths.md): cada etapa chama a
peça real e registra evidência própria.

## Como rodar

```bash
uv run --locked python -m unittest discover -s tests -v
```

É o mesmo comando do job `unittest` do CI
(`.github/workflows/testes.yml`); a pasta `tests/integration/` é descoberta
por ele porque é um pacote (`__init__.py`). Para rodar só a integração:

```bash
uv run --locked python -m unittest discover -s tests/integration -t tests -v
```

## Etapas do cenário limpo

| Etapa | Peça reutilizada | Evidência |
|---|---|---|
| `bootstrap` | `scripts/bootstrap_projeto.sh --tipo python` | projeto gerado em destino limpo com `AGENTS.md`, `src/hello.py` e `tests/test_hello.py` |
| `contexto` | `AGENTS.md` do projeto gerado, `scripts/pacote_contexto.py VTX-295`, referência a `golden-paths.md` | instruções com nome e governança; pacote com aceite, papel, dependências e verificação |
| `execucao` | tarefa sintética no projeto gerado + `scripts/ciclo_vida_agentes.py` | `src/saudacao.py` e `tests/test_saudacao.py` criados; tarefa transferida para aceite |
| `verificacoes` | `unittest discover` e `ruff check` no projeto gerado | suíte verde; ruff sem achados ou, sem o binário, etapa `parcial` nomeada como não medido, nunca como aprovação |
| `revisao` | `scripts/validar_handoff.py` (schema da VTX-253) + ciclo de vida | handoff válido, revisor diferente do produtor, aceite do receptor e conclusão |
| `preparacao_merge` | formato de veredito de `scripts/mesclar_pr.sh` | CI verde e veredito aprovado na HEAD exata; merge não executado e produtor não mescla o próprio PR |

## Falhas injetadas

Cada falha levanta `FalhaEtapa` com etapa, diagnóstico e as evidências das
etapas anteriores preservadas:

- `bootstrap`: destino não vazio; o bootstrap recusa e nada é gerado.
- `contexto`: pacote de tarefa inexistente (`VTX-999`); diagnóstico cita a
  tarefa e o comando.
- `verificacao`: teste vermelho injetado no projeto gerado; o diagnóstico
  traz a cauda da saída do unittest com o teste que falhou.
- `revisao`: handoff sem o campo `dono`; o schema recusa nomeando o campo.
- `merge`: veredito aprovado em outra HEAD; a preparação recusa por não
  cobrir a HEAD exata. CI vermelho, veredito fora do formato e veredito
  não aprovado também são recusados.

## Limites nomeados

- O cenário é sintético: a HEAD da preparação de merge é derivada das
  evidências e nenhum merge real, PR real ou chamada ao GitHub acontece.
- Não comprova o carregamento real no Cursor e no VS Code do Samuel:
  isso é o piloto VTX-279, ainda aberto e dependente dele.
- Não fecha a partida plug and play (VTX-277, parcial) nem o exemplo
  ponta a ponta nos dois editores (VTX-285, parcial): o harness compõe o
  que já existe e referencia os golden paths sem reescrevê-los.
- Sem ruff no ambiente, a etapa `verificacoes` fica `parcial` explícita;
  no CI o ruff vem do `uv sync --locked --extra dev` e é exigido.
