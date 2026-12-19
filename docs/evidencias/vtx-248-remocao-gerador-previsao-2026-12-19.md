# VTX-248 — remoção do gerador de previsão (2026-12-19)

Samuel decidiu em 2026-12-19 às 10:51 (America/Sao_Paulo): não quer previsão do gerador, quer a previsão própria de Devi, e mandou excluir os scripts e demais arquivos do gerador de previsão.

## Removido

- `scripts/previsao_backlog.py` — o gerador de previsão por throughput.
- `tests/test_previsao_backlog.py` — teste cuja única função era esse gerador.
- Seção "Previsão de conclusão" do `knowledge/ROADMAP.md` (regenerado pelo gerador oficial, sem a seção).

## Ajustado (referências ativas)

- `scripts/gerar_roadmap.py`: não importa nem chama o gerador de previsão; cabeçalho registra a decisão.
- `knowledge/gestao/estimativas.md` §3.1: previsão do backlog sem gerador; método geral segue como insumo de julgamento e a calibração da VTX-030 não muda.
- `knowledge/catalogo.yaml`: evidência/referências do documento de estimativas sem o teste removido.
- `knowledge/processos/metricas-software-house.md`: definição de dia ativo sem remeter à previsão do ROADMAP.
- `projects/sandbox-trail-code/scripts/medir_ab.py`: pergunta do piloto que apontava para o gerador removido substituída por `montar_evento` em `scripts/registrar_uso_acesso.py`; a saída histórica `exemplos/ab-medida-2026-12-16.json` e a tabela da VTX-186 ficam como medição da época, sem comparabilidade linha a linha numa nova corrida.

## Preservado como histórico

Diários do backlog, evidências da VTX-248/VTX-030, plano da VTX-248 e registros de frequência antigos não foram reescritos: contam o que existiu. A VTX-248 segue concluída no histórico; o entregável dela foi removido por decisão posterior de Samuel. A VTX-030 segue parcial nomeada aguardando concepção/aceite/retrospectiva do med-hub parado, sem cobrança; esta remoção não fecha a VTX-030.

## Declaração de reuso

Reaproveitados: `scripts/gerar_roadmap.py` e `scripts/backlog_lib.py` (geração do ROADMAP), `knowledge/gestao/estimativas.md` (método), catálogo e índice existentes. Lacuna: nenhuma; a auditoria de referências foi por busca textual em todo o repositório, separando referência ativa de histórico.
