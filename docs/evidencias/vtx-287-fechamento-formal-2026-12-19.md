# VTX-287 — fechamento formal: cliente nasce com instruções próprias

Produtor Devi nos bastidores, 2026-12-19 (watchdog das 15:05, regra da
vaga do orquestrador de Samuel das 11:00, refinada às 11:08/11:18/11:19).
Pacote inteiro pronto para a vaga, sem PR aberto pelo produtor.

## Aceite e estado encontrado

Aceite original: o template do cliente ganha instruções para humano e
agentes, sincronizadas como arquivo gerido
(`templates/projeto/docs/instrucoes-de-uso.md`).

Na main `3f3fa4c80e2d592bba653d2a82678646ce06c289` o aceite já estava
cumprido e o diário de 2026-12-14 já registrava a VTX-287 como
concluída (PR #241 aprovado na HEAD `a94cd98`, CI 12/12, merge
`240c66e92ac881052913b7b60f35bddfd210715b`), mas o mestre
`backlog/projeto.yaml` seguia `a fazer` — divergência que mantinha a
tarefa aparentemente executável e bloqueava formalmente a VTX-301, que
depende dela. Fila reconfirmada pela API antes de produzir: único PR
aberto #841 (VTX-300 lote 77, parcial nomeada em revisão); pacotes
VTX-076 (aguardando aprovação expressa de Samuel), VTX-154 e VTX-252
atrás da vaga, área disjunta, nenhum pacote duplicado.

## Evidência do aceite na árvore atual

- `templates/projeto/docs/instrucoes-de-uso.md`: entrada operacional
  para a pessoa responsável e para agentes, classificação A0–A3,
  segurança e dados (só fixtures sintéticas), entrega e retomada com
  handoff, referências do projeto.
- Arquivo gerido: o par
  `templates/projeto/docs/instrucoes-de-uso.md` →
  `docs/instrucoes-de-uso.md` está na lista de geridos de
  `scripts/sincronizar_regras.py` e no inventário de templates, logo
  cliente já criado recebe a atualização pela sincronização de regras.
- Entrada: `README.md` e `AGENTS.md` do template apontam as
  instruções de uso.
- Contrato novo `tests/test_vtx287_instrucoes_cliente.py` (5 testes):
  seções humano/agentes e A0–A3, par gerido e inventário, entrada do
  template e reconciliação mestre/diário/INDEX, para a divergência de
  status não voltar.

## Reconciliação deste pacote

Mestre: VTX-287 `a fazer` → `concluído`, com nota citando esta
evidência. Diário de 2026-12-19: uma entrada `concluído`. INDEX:
linha desta evidência. Frequência: registro do produtor em união de
ids únicos. ROADMAP regenerado pelo gerador
(`scripts/gerar_roadmap.py`), nunca editado à mão; saiu idêntico
(37 pendentes, a VTX-287 já estava fora pelo diário), logo fora do
diff. Sem pendência nomeada: o aceite está integralmente na main;
a VTX-301 fica destravada formalmente para a fila.

## Validação local

Suíte do arquivo novo e vizinhos de bootstrap, sincronização e
template do projeto executados localmente; `validar_backlog.py` e
`validar_index.py` ok; ruff indisponível local declarado (lint no CI
integral da revisão independente, na HEAD final exata). Só dado
sintético; sem A2, custo, publicação, segredo, dado real ou pessoal
ou mudança administrativa. Produtor não revisa nem mescla o próprio
pacote; o orquestrador abre pela vaga após o #841 e os pacotes
anteriores, sincronizando em união sem reversão se a main avançar.

## Declaração de reuso

Reaproveitados e úteis: `templates/projeto/docs/instrucoes-de-uso.md`,
`scripts/sincronizar_regras.py`, `templates/INVENTARIO.json`,
`tests/test_bootstrap_projeto.py`, `tests/test_sincronizar_regras.py`,
`tests/test_vtx060_template_projeto.py` (modelo de fechamento formal
com divergência mestre/diário), `backlog/2026-12-14.yaml` (evidência
do PR #241), `knowledge/INDEX.md`, `backlog/projeto.yaml`,
`backlog/2026-12-19.yaml` e
`registro/frequencia-acesso/2026-12.jsonl`. Lacunas: ruff local
indisponível; nenhum validador genérico de divergência mestre/diário
existia para todas as tarefas, por isso o contrato ficou no arquivo
da VTX-287.
