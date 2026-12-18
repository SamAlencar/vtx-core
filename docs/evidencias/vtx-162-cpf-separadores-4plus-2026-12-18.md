# VTX-162 — CPF/CNPJ com 4+ separadores: lacuna e correção (18/12/2026)

## Base e escopo

- Repositório: `SamAlencar/vtx-core`.
- Base de trabalho: `c73e69ee980ff939655751236f98eaf789fcec2f`.
- Continuação após PR #758, já incorporado. Única tarefa: VTX-162.
- Produtor (ChatGPT) registrou a lacuna de forma documental; o revisor
  corretor independente implementou a correção neste mesmo PR, só com
  dado sintético, sem captura nem dado real/pessoal.

## Achado, exclusivamente sintético

O validador `scripts/validar_dataset_fine_tuning.py` limitava a 1–3 os
separadores entre grupos nos padrões `cpf_formatado` e
`cnpj_formatado`. Quatro ou mais separadores repetidos na mesma
fronteira escapavam:

```text
000....000....000....00
```

Variantes do mesmo mecanismo, reproduzidas só com sintético na HEAD do
produtor e também escapando: CEP com 3+ separadores ou espaços
repetidos (teto 1–2), cartão e telefone com separador repetido
(separador único), telefone sem parênteses com separador repetido, IP
com pontos repetidos, e-mail com pontos repetidos no domínio, domínio
nu com pontos repetidos e par de coordenadas com ponto ou vírgula
repetidos.

## Correção do revisor neste PR

Separador entre grupos sem teto nos padrões agrupados do mesmo
validador fail-closed: CPF/CNPJ (classe de separadores `+` em vez de
`{1,3}`), CEP (`[- ]+`; sem ponto, porque `12345.678 mm` é medida
legítima), cartão, telefone com e sem parênteses, IP, domínio, e-mail
(domínio) e coordenada. Nenhum validador paralelo foi criado.

Regressões sintéticas em `tests/test_vtx162_dataset_fine_tuning.py`
(`test_revisao_769_separador_repetido_sem_teto`): 15 variantes recusadas
sem ecoar valor. Sondagem local do revisor na árvore preparada: 21
variantes recusadas e 6 legítimas aceitas; ruff indisponível no
ambiente local do revisor, declarado — lint e suíte integral valem
pelo CI na HEAD final exata. Contrato
`knowledge/engenharia/ia/dataset-fine-tuning.md` §4 atualizado com a
regra.

## Continuidade da revisão (rodada das 04:05)

O CI vermelho da HEAD anterior era só `unittest`/`ci-required` por um
registro de frequência do produtor com `uso` fora do enum
(`novo`; o esquema aceita `reaproveitado`/`consultado`) — corrigido no
registro, sem mudar o sentido. Variantes do mesmo mecanismo de
separador entre grupos, reproduzidas só com sintético e fechadas no
mesmo validador: CPF/CNPJ com pontuação fora da classe estreita
(`;`, `*`, barra invertida, `#`, ponto médio, bullet), colchetes e
ditado (`ponto`/`traço`); CEP/cartão/telefone com `_`, `/`, `;` ou
`:`; IP com vírgula, ponto e vírgula ou `_`; coordenada com `;`,
vírgula decimal ou só espaço entre o par. Regressão
`test_revisao_769_continuidade_separadores`: 24 variantes recusadas e
4 legítimas aceitas (grupo solto, lista com vírgula espaçada, medida
com vírgula decimal, dimensão), sem sobrebloquear. Sincronização em
união sem reversão sobre a main atual (merge do PR #764): mestre só a
linha VTX-162, diário uma entrada `aguardando`, frequência em união
com ids únicos, ROADMAP fora do diff com paridade no gate qualidade.
Ressincronização em união sobre a main do merge do PR #755 durante a
revisão (mestre/diário/frequência), sem reversão.

## Continuidade da revisão (rodada das 04:35)

Achado do revisor dedicado do ChatGPT (comentário 7833491681, HEAD
antiga): registro de frequência do produtor com `uso` fora do enum —
já reconciliado na rodada anterior (uso corrigido para o enum,
`unittest` verde) e reconfirmado nesta rodada, sem duplicar. Variantes
do mesmo mecanismo de separador entre grupos, reproduzidas só com
sintético na HEAD despachada e fechadas no mesmo validador: símbolo
fora da classe estreita de pontuação entre grupos de CPF/CNPJ (§, ★,
€, ¶ e afins — separador vira qualquer sequência sem letra nem
dígito), ditado `barra`/`vírgula`, e separador alternativo `*`, `|`,
`#`, `@` ou `§` em CEP (sem ponto nem vírgula, medida legítima),
cartão, telefone com e sem parênteses, IP, coordenada, e-mail e
domínio. Regressão `test_revisao_769_simbolo_fora_da_classe`: 19
variantes recusadas e 5 legítimas aceitas (seção solta, símbolo
solto, dimensão com `x`, lista, medida), sem sobrebloquear dimensão,
versão, arquivo, `tipo_projeto`/`tipo_obra` nem `pixel_mm`/`piso`.
Sondagem local sintética na árvore preparada; ruff indisponível no
ambiente local do revisor, declarado — lint e suíte integral valem
pelo CI na HEAD final exata. Contrato §4 atualizado com a regra.

## Limites contra sobrebloqueio

Continuam aceitos: `3000 mm`, `12345.678 mm`, versão `1.2.3` (inclusive
`1....2....3` fora de agrupamento identificador), arquivo
`parede.ifc` (inclusive `parede....ifc`), faixa `1000----2000 mm`,
data `2026-12-18` e os campos genéricos `pixel_mm`, `piso`,
`tipo_projeto` e `tipo_obra`.

## Reconciliação e ROADMAP

- `backlog/projeto.yaml`: VTX-162 permanece `aguardando`; nota recebe a
  correção do revisor.
- `backlog/2026-12-18.yaml`: a entrada existente de VTX-162 recebe a
  continuação da correção, sem duplicar o ID.
- `knowledge/ROADMAP.md`: fora do diff; status, título e entregável sem
  mudança, paridade pelo gerador no gate qualidade/CI.
- `registro/frequencia-acesso/2026-12.jsonl`: registros declarativos do
  produtor e do revisor, ids únicos.

## Reuso

Reutilizados o validador existente, o teste contratual existente, o
contrato `knowledge/engenharia/ia/dataset-fine-tuning.md`, a evidência
da rodada anterior, o esquema de frequência, o mestre e o diário —
todos úteis; nenhuma lacuna de reuso encontrada além da própria brecha
de separador, fechada no mesmo validador. Não foi criado validador
paralelo, novo conjunto de captura ou dado de teste real.

## Parcial nomeada e pendências

VTX-162 continua **não concluída**, status `aguardando`. A lacuna de
separador deste follow-up está fechada em código com regressão; a
tarefa segue parcial nomeada pelas pendências de ativação.

Pendências inalteradas, com donos: Samuel (lançamento, validação
comercial até 3 clientes pagantes, decisão de ativar captura e
provedor/custo), advogado + VTX-160 e encarregado VTX-083
(consentimento final/governança), produto (captura só após opt-in,
anonimizador na origem, vínculo fora do dataset, opt-out, expurgo,
acesso restrito) e qualidade/VTX-163 (lote real validado e evals). Sem
A2 executada, captura, custo, publicação, segredo, dado real/pessoal
ou mudança administrativa; só sintético.

O produtor não revisa nem mescla o próprio PR; veredito e merge são do
revisor corretor independente, na HEAD final exata com CI integral
verde.
