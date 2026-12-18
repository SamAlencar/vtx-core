# VTX-300 — lote 69: inteiro aninhado no validador (2026-12-17)

Base: `01c66b971fff587315e886f9c656f953e2863946` (main reverificada
pela API; PRs abertos ao produzir: #721 VTX-030 e #722 VTX-062,
áreas disjuntas não tocadas). A main avançou durante a produção
(merge do #722/VTX-062, main `52e0de70`): sincronização em união
sem reversão de mestre, diário, INDEX e frequência (240 registros,
ids únicos) preservando a VTX-062 antes do push. Produtor não
revisa nem mescla o próprio PR.

## Reverificação dos bloqueados (contagem na main atual)

Sem mudança desde o lote 68: **144 registros, 134 completos,
10 pendentes, 0 sem registro** e 75 recursos, pela CLI do
validador. Os 10 bloqueados seguem intactos:

- Seis exclusões de escopo da matriz do lote 36, mantidas fora pela
  decisão A2-2026-003: `versionamento-ifc.md` (VTX-151),
  `funcoes-de-dominio.md` (VTX-146), `graphify.md`,
  `piloto-trail-code.md`, `plataforma-acompanhamento.md` e
  `competencias-especializadas.md`. Dono do desbloqueio: Samuel
  (revogar a exclusão).
- Registros de tarefas não concluídas: backup e restauração
  (VTX-251), sandbox de código (VTX-147), contas de serviço
  (VTX-292) e golden paths (VTX-285). Dono do desbloqueio: cada
  tarefa fechar com evidência verificável.

Nenhuma promoção, atribuição de maturidade, proprietário ou revisão
foi inferida; A2-2026-003 não foi executada. O restante executável
real estava no instrumento do aceite de metadados/descoberta.

## Lacuna reproduzida (só sintético)

Sondagem da frente do ChatGPT, reverificada e reproduzida só com
sintético na main atual: `contem_sensivel_recursivo()` só inspecionava
texto e bytes. Identificador sintético com dígito verificador válido
gravado **sem aspas** vira inteiro no YAML e escapava da varredura —
em lista, mapa aninhado, chave de mapa e conjunto —, inclusive em
campo opcional de recurso, onde `validar()` retornava zero achados.
O mesmo mecanismo alcançava a forma negativa, o `float` integral de
notação científica/`!!int`/underscore do YAML e o identificador com
um zero à esquerda perdido na conversão para número (10/13 dígitos).

Nos campos de documento (`maturidade`, `evidencia`, `referencias`,
campo extra) o inteiro já era recusado sem eco pelos contratos de
tipo/allowlist dos lotes anteriores; a lacuna era a varredura
recursiva usada nos campos do recurso.

## Correção (fail-closed, mesmo validador)

- `_numero_contem_documento()` em `scripts/validar_catalogo.py`:
  inteiro (não booleano) e `float` integral passam pela mesma
  conferência de dígito verificador de CPF/CNPJ do texto, incluindo
  a forma completa de 11/14 dígitos quando um zero à esquerda se
  perdeu. A magnitude é checada antes de converter, para inteiro
  gigante não derrubar a varredura.
- Sem sobrebloqueio: número comum/pequeno (inclusive
  `revisar_em_dias`), booleano, decimal não integral, 11 dígitos sem
  dígito verificador e identificador embutido em número maior
  passam, como já passavam em texto.
- Nenhum registro do catálogo ou dos recursos foi alterado: o
  validador endurecido aprova o vigente (144/134/10/0, 75 recursos).

## Evidência e testes

- Regressão sintética em `tests/test_catalogo_coringa.py`
  (`test_inteiro_aninhado_com_identificador_valido_recusado`),
  identificador montado em tempo de execução: formas aninhadas,
  chave, conjunto, negativo, `float` integral e zero perdido são
  recusados; recurso com campo opcional aninhado vira achado
  nomeado sem ecoar o valor e número legítimo passa.
- Local: 3/3 testes do recorte (lote 69, lote 68 e CLI do catálogo
  vigente), 23/23 em `tests/test_vtx300_lote67.py` +
  `tests/test_catalogo_uso.py` e CLI aprovando o catálogo vigente;
  ruff indisponível local (declarado) e suíte completa só no CI.
- Contagens antes e depois idênticas: 144 registros, 134
  completos, 10 pendentes, 0 sem registro.

## Declaração de reuso

Reaproveitados sem duplicar: o validador
`scripts/validar_catalogo.py`, sua conferência de dígito verificador
(`_contem_documento`, lote 67) e a varredura iterativa por identidade
(lote 68); `tests/test_catalogo_coringa.py` como suíte coringa
existente; a evidência do lote 68 como fonte da lista de bloqueados;
`knowledge/INDEX.md` e o registro de frequência da VTX-076. Nenhum
validador paralelo, documento, script ou template novo além deste
arquivo de evidência.

## Correção do revisor independente

Variante do mesmo mecanismo reproduzida só com sintético na revisão:
identificador válido com **dois** zeros à esquerda, gravado sem
aspas, vira inteiro de 9 dígitos (CPF) ou 12 dígitos (CNPJ) e ainda
escapava, pois a correção original só completava um zero perdido
(10/13 dígitos). A faixa de magnitude passou a cobrir 9–14 dígitos e
a forma completa é conferida com até dois zeros restaurados, sem
sobrebloquear número de 9/12 dígitos sem dígito verificador válido;
regressões sintéticas no mesmo teste coringa. Sem ampliar escopo:
os 10 bloqueados seguem intactos e A2-2026-003 não foi executada.

## Limites e pendência nomeada

- VTX-300 segue **parcial/em andamento**: restam os 10 bloqueados
  acima, até as exclusões serem revogadas por Samuel ou as tarefas
  donas (VTX-251, VTX-147, VTX-292, VTX-285) fecharem com
  evidência.
- O endurecimento não promove registro, não infere metadado e não
  declara maturidade de documento algum.
- Sem A2 executada, custo, publicação, segredo, dado real/pessoal
  ou mudança administrativa. ROADMAP somente pelo gerador oficial
  `scripts/gerar_roadmap.py` (rodado localmente: 37 pendentes, sem
  diff); neste lote status, título e entregável da VTX-300 não
  mudam.
