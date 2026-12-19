# VTX-030 — id homóglifo não esconde reabertura no calibrador (watchdog 15:35)

Parcial nomeada (não concluída), status `aguardando` preservado. Produtor
Devi nos bastidores em 2026-12-19, regra da vaga do orquestrador: pacote
inteiro pronto atrás da vaga, sem abrir PR; produtor não revisa nem mescla
o próprio pacote. Fila e main reconfirmadas pela API antes de produzir:
único PR aberto #841 (VTX-300 lote 77, parcial nomeada em revisão), main
`3f3fa4c80e2d592bba653d2a82678646ce06c289`; pacotes prontos VTX-076
(aguardando aprovação expressa de Samuel para a sincronização, intocada),
VTX-154, VTX-252 e VTX-287 atrás da vaga, VTX-310 em execução em outra
frente — nenhum tocado. Área disjunta: calibrador de estimativa da
VTX-030.

## Lacuna reproduzida só com sintético

A variante de caixa, invisível ou separador de id relevante já era
recusada, mas o esqueleto do id só removia caixa e não alfanumérico:
homóglifo de outro alfabeto (te/ha cirílicos, tau/chi/nu gregos, che/be
cirílicos imitando 4/6) e forma de compatibilidade Unicode (largura
cheia, circulado, negrito matemático, dígito sobrescrito/circulado,
romano, modificador) com a história VTX-245 reaberta no diário eram
ignorados pela cronologia, e o aceite durante a reabertura devolvia
`calibrada`. Leet de dígito (L/S no lugar de 1/5) escapava igual. Na
mesma leitura crua, backlog com UTF-8 inválido escapava como
`UnicodeDecodeError` em vez da recusa limpa de backlog ilegível.

## Correção fail-closed no mesmo calibrador

`scripts/calibracao_estimativa.py`: `_id_normalizado` vira esqueleto com
NFKC (compatibilidade desfeita), caixa dobrada, mapa de
homóglifos/substitutos visuais por codepoint (sem glifo ambíguo no
código-fonte) e acento removido; só o esqueleto comparado aos ids
relevantes (VTX-197/245/246/247) usa o mapa, id exato e id de outra
tarefa não são afetados. Leitura crua e mescla recusam UTF-8 inválido
como backlog ilegível, sem eco. Documento
`knowledge/gestao/estimativas.md` espelhado.

## Evidência local

- Regressão nova em `tests/test_calibracao_estimativa.py`: 16 variantes
  recusadas, 3 controles aceitos (id exato com conclusão registrada e
  aceite depois, outra tarefa VTX-248, id mais longo VTX-2450) e UTF-8
  inválido recusado sem eco.
- Suíte do arquivo local: 32/32 (backlog real lido pelos arquivos do
  backlog obtidos pela API; nenhum aceite inferido).
- `py_compile` ok; ruff indisponível local declarado, lint no CI
  integral da revisão independente na HEAD exata.
- INDEX, mestre (só nota VTX-030), diário de 2026-12-19 (uma entrada
  `aguardando` já existente, nota acrescentada) e frequência em união
  reconciliados; ROADMAP regenerado pelo gerador localmente e idêntico
  ao versionado (37 pendentes), fora do diff.

## Declaração de reuso

Reaproveitados e úteis: `scripts/calibracao_estimativa.py` (mecanismo de
id variante e cronologia já existente), `scripts/backlog_lib.py`
(leitura estrita), `tests/test_calibracao_estimativa.py` (backlog
sintético e regressões de cronologia), `knowledge/gestao/estimativas.md`
(contrato espelhado), `knowledge/INDEX.md`, `backlog/projeto.yaml`,
`backlog/2026-12-19.yaml` e `registro/frequencia-acesso/2026-12.jsonl`.
Lacuna procurada e não encontrada: normalizador de esqueleto de id
compartilhado reutilizável — o existente era local ao calibrador e sem
compatibilidade/homóglifo, por isso a correção ficou nele. Ruff local
não encontrado.

## Pendência nomeada

Inalterada, dono Samuel: concepção do med-hub com ele como cliente
quando retomar (desenho aprovado como portão), depois aceite do
incremento e retrospectiva registrando prazo real e erro de calibração;
sem cobrança repetida. Sem A2 executada, custo, publicação, segredo ou
dado real/pessoal; só sintético. Orquestrador abre pela vaga após #841,
VTX-076, VTX-154, VTX-252 e VTX-287, sincronizando em união sem reversão
se a main avançar.
