# Inventário do arsenal de scripts

> VTX-076 · F10 — Automação  
> Estado: inventário inicial, instrumento reprodutível e registro declarado de frequência de acesso entregues parcialmente; coleta empírica até 2027-01-13 e economia de tokens aguardam amostra.

## Objetivo e método

Identificar rotinas recorrentes do desenvolvimento que justificam um comando reproduzível, priorizando frequência, redução de repetição/contexto e risco de erro manual. O inventário foi construído a partir do backlog mestre, dos scripts existentes, do histórico Git e dos fluxos documentados no repositório.

**Separação obrigatória das evidências:** commits que tocam um arquivo medem manutenção/evolução, não invocações. Frequência de uso só pode ser contada por eventos explícitos de execução em JSONL versionado, com fonte rastreável. Economia de tokens só pode ser calculada por pares comparáveis de tokens antes/depois; ausência de amostra resulta em métrica indisponível, nunca em zero ou estimativa.

## Amostra inicial verificável (14/12/2026)

A consulta à API GitHub do histórico da main em `f46004ad4e7eedd09c3ac11649da99227728b935` encontrou:

| Arquivo | Commits que tocaram o arquivo |
|---|---:|
| `scripts/pacote_contexto.py` | 9 |
| `scripts/gerar_roadmap.py` | 6 |
| `core/agente/telemetria.py` | 2 |

Os SHAs completos e as datas estão preservados em `docs/evidencias/vtx-076/amostra-inicial.json`. Esses 17 registros são uma amostra de manutenção do código, não frequência de uso. Não foi localizado log de execução versionado elegível para atribuir invocações às rotinas: invocações observadas = **0 evidências**, não “zero usos”. Comparações válidas de tokens = **0**; economia = **não mensurável**.

## Instrumento reprodutível

Executar na raiz do repositório:

```bash
python scripts/arsenal/medir_uso.py
```

O relatório JSON separa commits por arquivo, invocações explicitamente registradas e comparações de tokens. Para eventos de uso/comparação, passe `--eventos CAMINHO.jsonl`. Cada linha precisa ser JSON e conter:

- Invocação: `tipo=invocacao`, `rotina`, `data` (AAAA-MM-DD) e `fonte` apontando para arquivo já versionado no mesmo repositório (opcional sufixo `#L<n>`).
- Comparação: `tipo=comparacao_tokens`, os mesmos campos e `tokens_antes`/`tokens_depois` inteiros não negativos; `tokens_antes` deve ser maior que zero.
- Linhas inválidas, fontes ausentes/não versionadas e comparações sem base são excluídas e contabilizadas. Nenhum texto de prompt, payload, identificador de cliente ou dado pessoal deve ser registrado.

O histórico Git é contado com `git log` para os três arquivos de referência e permanece em coluna distinta. O instrumento não interpreta telemetria local ignorada pelo Git nem presume que uma mudança de código executou a rotina. A telemetria existente em `core/agente/telemetria.py` mede tokens/custo por execução, mas seus arquivos JSONL operacionais são ignorados pelo Git e não contêm, por si, o nome da rotina do arsenal; portanto não constituem evidência versionada suficiente para esta medição.

## Frequência de acesso a arquivos (2026-12-16)

Decisão de Samuel em 2026-12-16: controlar a frequência de acesso dos
agentes aos arquivos (skills, knowledge, scripts, templates, prompts) para
identificar lacunas, arquivos desnecessários, consistência do fluxo,
melhorias nos prompts, aproveitamento de recursos, eficiência e
coordenação. O instrumento do PR #335 foi **estendido**, não duplicado:
`medir_uso.py` ganhou validação de esquema, leitura dos registros e
agregador de frequência, mantendo separadas as séries de manutenção Git,
invocações, tokens e acesso declarado.

- Registro leve e obrigatório por execução/PR em
  `registro/frequencia-acesso/AAAA-MM.jsonl`, com esquema em
  `registro/frequencia-acesso/esquema.json` e regras no README do registro:
  tarefa, projeto, papel, arquivos com tipo, uso (reaproveitado ou só
  consultado) e utilidade, lacunas (não achou, desatualizado, incompleto,
  conflitante), resultado e sucesso do fluxo (desfecho da tarefa, CI,
  retrabalho de revisão). Sem dado pessoal nem segredo. Contrato
  consumível pela plataforma de acompanhamento (F11, VTX-087/VTX-089),
  fragmentável por projeto e papel, com fixture sintética em
  `registro/frequencia-acesso/fixture-sintetica.exemplo.json`. A tela já
  foi mesclada no `SamAlencar/vtx-acompanhamento` PR #10 (merge
  `beeaec43`), com fixture sintética alinhada a este esquema; dado real
  somente atrás do Access da VTX-096.
- Agregador: `python scripts/arsenal/medir_uso.py --formato markdown`
  (frequência por arquivo/tipo/papel, reaproveitamento por tarefa, lacunas
  recorrentes, universo sem acesso registrado, cobertura e viés).
- Obrigação incorporada ao SOP
  (`knowledge/processos/fluxo-entre-agentes.md` §3.4), aos prompts
  `executar-tarefa` e `revisar-pr` e aos papéis Orquestrador/Revisor, com
  teste de contrato.
- Primeiro relatório real, com cobertura parcial declarada (4
  retrospectivos com fonte + 2 declarados, produtor e revisor), em
  `docs/evidencias/vtx-076/primeiro-relatorio-frequencia-2026-12-16.md`.
  Acesso passado sem evidência versionada não foi reconstruído.
- Endurecimento fail-closed do instrumento (2026-12-17, parcial nomeada):
  caminho canônico único por arquivo (sem `./`, `//`, segmento `.`/`..`,
  espaços nas bordas nem fragmento em `arquivos[].caminho`), `data` só
  `AAAA-MM-DD`, linha corrompida (UTF-8 quebrado, chave JSON duplicada,
  `NaN`/`Infinity`) contada inválida sem derrubar o relatório, período
  inválido/invertido e `--acessos` inexistente falhando sem relatório em
  vez de cobertura zero fabricada, e universo sem duplicados. Evidência em
  `docs/evidencias/vtx-076/endurecimento-fail-closed-2026-12-17.md`. A
  coleta segue até 2027-01-13; nada disso fecha a VTX-076 nem libera
  VTX-078/079/080.
- Segundo endurecimento fail-closed (2026-12-17, parcial nomeada): tipo
  malformado não derruba o validador, data futura e tetos de
  `pr`/retrabalho/arquivos/lacunas recusados, caminho sem
  controle/invisível/percent-encoding/NFD nem duplicado por caixa,
  diretório sem `.jsonl` falha sem relatório, agregador recusa registro
  não validado/duplicado, evento exige campos exatos e rotina slug, e
  fonte de eventos ausente é sinalizada em vez de zero silencioso.
  Evidência em
  `docs/evidencias/vtx-076/endurecimento2-fail-closed-2026-12-17.md`.
  Coleta segue até 2027-01-13; VTX-078/079/080 seguem bloqueadas e
  frequência declarada não prova desuso.
  Revisão independente fechou variantes restantes (lacuna duplicada,
  grafia disfarçada de segredo/contato, caminho fullwidth/variação,
  `.jsonl` vazio/aninhado/linkado, universo duplicado por caixa).

## Período de coleta

**15/12/2026 a 13/01/2027**, inclusive. Registrar somente observações reais, com fonte versionada. Ao final do período, recalcular o relatório; se não houver amostra suficiente, manter frequência e economia como não mensuráveis e solicitar a evidência faltante, sem alterar o aceite por inferência.

## Rotinas candidatas

| Ordem | Rotina / referência | Frequência esperada (hipótese) | Economia de repetição/contexto (hipótese) | Prioridade | Resultado esperado |
|---|---|---|---|---|---|
| 1 | Pré-verificação de PR — VTX-078 | Alta: a cada PR | Alta: agrega comandos e resultados num resumo único | P1 | Executar verificações existentes; não substitui CI nem revisão humana. |
| 2 | Verificação de dependências e segredos — VTX-079 | Alta em PRs; recorrente em manutenção | Alta: padroniza chamadas e evita inspeções manuais repetidas | P1 | Orquestrar ferramentas existentes sem alterar políticas ou configuração de segurança. |
| 3 | Prontidão pré-deploy — VTX-080 | Média: antes de cada release | Alta: checklist consolidado reduz omissões e coleta repetida | P2 | Diagnóstico somente leitura; nunca executar deploy. |
| 4 | Seleção da próxima tarefa e montagem de contexto — scripts existentes | Hipótese: por sessão/tarefa | Hipótese: reduz buscas e leitura irrelevante | Já atendida | Reutilizar `scripts/proxima_tarefa.py` e `scripts/pacote_contexto.py`; não criar duplicatas. |
| 5 | Validação do backlog, ROADMAP e links — scripts existentes | Hipótese: em alterações documentais/PRs | Hipótese: consolida validações repetidas | Já atendida | Reutilizar `scripts/validar_backlog.py`, `scripts/gerar_roadmap.py` e `scripts/verificar_links.py`. |
| 6 | Diagnóstico e partida do ambiente — scripts existentes | Hipótese: abertura/troca de ambiente | Hipótese: evita diagnóstico manual repetido | Já atendida | Reutilizar `scripts/doctor.py` e `scripts/partida.py`. |

## Critérios de priorização

1. Frequência observada, separada de hipótese e manutenção do código.
2. Economia medida por pares de tokens comparáveis, não por impressão de redução de contexto.
3. Reuso de ferramentas e scripts já adotados; não duplicar controles.
4. Falha segura: propagar códigos de saída e distinguir ferramenta ausente de resultado aprovado.
5. Entradas/saídas documentadas, modo somente leitura e testes determinísticos.

## Sequenciamento e fronteiras

- **VTX-076:** inventário e instrumento entregues parcialmente; falta coleta empírica suficiente para frequência e economia.
- **VTX-078, VTX-079 e VTX-080:** permanecem itens separados e dependentes de VTX-076; não implementados neste PR.
- **VTX-077:** permanece cancelada.
- **VTX-081:** parcial nomeada entregue em 2026-12-17 — receitas em `skills/` dos scripts existentes; permanece `aguardando` as receitas de VTX-078/079/080 após a coleta (VTX-077 cancelada não gera receita).
- Nenhuma rotina autoriza publicação, deploy, alteração de permissões, uso de credenciais ou serviço pago.
- Nenhum gate, workflow ou controle de qualidade/segurança de outra frente foi alterado.

## Aceite e pendências

- [x] Inventário inicial e rotinas candidatas documentados.
- [x] Instrumento reprodutível com validação de fontes versionadas e testes determinísticos.
- [x] Amostra inicial do histórico Git com SHAs completos.
- [x] Registro declarado de frequência de acesso por execução, com esquema, agregador, testes e obrigação nos prompts/SOP (2026-12-16).
- [ ] Coletar invocações reais, registros de acesso e comparações de tokens no período **15/12/2026 a 13/01/2027**.
- [ ] Revisão independente e CI verde na HEAD exata do PR.

**Status:** VTX-076 permanece **em andamento**. Este incremento é **PARCIAL**: commits históricos medem manutenção, não execução; a frequência de acesso é declarada e a cobertura inicial é parcial (primeiro relatório de 2026-12-16); não há comparação empírica de tokens. VTX-078 continua bloqueada pela dependência aceita.
