# Inventário das ferramentas Tekto para a v1 (Calc, Docs, Model)

> Domínio BIM · VTX-164 · Revisado em 2026-12-16
> Fonte do inventário: levantamento informado pelo Eng em 31/10/2026,
> registrado em [lacunas-vtx.md](../docs/lacunas-vtx.md). Este documento
> classifica esse insumo para a v1 da plataforma-projetos; ele **não**
> reverificou os repositórios tek, e nenhum número abaixo deve ser lido
> como estado atual deles sem uma nova conferência datada.

## 1. Conceitos

A divisão acordada em 31/10/2026 é: **Tekto** guarda o conhecimento de
engenharia (funções, cálculo, normas) e a **VTX** constrói a plataforma.
A plataforma **consome** os repositórios tek pelas interfaces deles; não
copia código nem conteúdo para dentro do `vtx-core`. Adaptações nos
repositórios tek que travam a F13 entram como itens «VTX-F13» nos
backlogs tek (no mestre, TC-127 e TD-086, que não bloqueiam: os
repositórios são usados como estão enquanto estiverem pendentes); o
restante da Tekto segue pausado até a VTX terminar.

Classificação usada na tabela, sempre **para a v1 da plataforma**:

- **pronta** — a plataforma consome como está, pela interface existente,
  sem adaptação tek bloqueante; falta só a integração do lado VTX.
- **parcial** — a ferramenta existe, mas entrar na v1 depende de
  adaptação, contrato estável, pipeline do lado VTX ou confirmação
  ainda não registrada (por exemplo, licença).
- **ausente** — a capacidade não existe em repositório tek no insumo;
  ou fica fora da v1, ou a VTX a constrói (com tarefa própria).

## 2. Metodologia

Cada ferramenta foi classificada por quatro perguntas, respondidas só
com o insumo datado e com o que já existe neste repositório:

1. **Maturidade** — o que o insumo de 31/10/2026 afirma que existe
   (ferramentas, testes, exemplos), sem extrapolar.
2. **Interface** — como a plataforma chamaria: MCP, arquivos Markdown,
   módulos Python ou cliente próprio.
3. **Licença** — o insumo não informa a licença de nenhum repositório
   tek. Como a regra é consumir sem copiar, a licença não bloqueia o
   consumo pela interface; ela é pendência obrigatória **antes** de
   embutir, copiar ou redistribuir qualquer parte. Nenhuma licença é
   presumida neste inventário.
4. **O que falta para a v1** — a pendência nomeada, com a tarefa VTX
   ligada quando ela já existe.

## 3. Inventário

| Ferramenta | Maturidade (insumo 31/10/2026) | Interface | Licença | v1 | O que falta para entrar na v1 |
|---|---|---|---|---|---|
| tek-calc | Servidor MCP com 51 ferramentas de cálculo (NBR 6118), respostas JSON com unidades e cerca de 800 testes | MCP (ferramentas chamáveis pela IA) | não informada no insumo; confirmar antes de embutir ou copiar | **pronta** | Só integração VTX: expor as ferramentas pelo padrão de funções de domínio (VTX-146) e consumir nos quantitativos/memoriais (VTX-159). Contrato JSON estável é adaptação tek pendente (itens VTX-F13); enquanto não vier, a integração trata o formato atual como instável e valida unidades na borda |
| tek-docs | Markdown com índices de normas e modelos | Arquivos Markdown (leitura/indexação) | não informada no insumo; confirmar antes de embutir ou copiar | **parcial** | Pipeline de indexação/RAG do lado VTX sobre os Markdown, com citação da fonte e sem reproduzir texto de norma; curadoria do que entra no índice. Sem isso, é acervo legível, não capacidade da plataforma |
| tek-catalog | `tools/ifc_base.py` (IFC4X3_ADD2, milímetros, tipos, material) e `ids_base.py`/`validar.py` (validação IDS via ifctester) | Módulos Python (importação) | não informada no insumo; confirmar antes de embutir ou copiar | **parcial** | Empacotar o `ifc_base` como dependência instalável é adaptação tek pendente. A VTX já tem receitas próprias equivalentes na skill IFC de backend (VTX-145), então a v1 não depende dele; adotar só se o pacote vier com versão e licença confirmadas |
| tek-model | Exemplos IfcOpenShell (parede, cópia de item), `conhecimento.json` e fluxo de aprovação de mudanças por IA | Exemplos e JSON de conhecimento (leitura) | não informada no insumo; confirmar antes de embutir ou copiar | **parcial** | Serve de referência para o domínio BIM/IFC (VTX-143) e para o versionamento (VTX-151), não como motor da v1: faltam os elementos paramétricos (ver lacunas) e uma interface chamável estável; o fluxo de aprovação é insumo de desenho, não componente reutilizável como está |
| tek-studio | Cliente MCP com cartões de proposta auditados; aplicar o cartão no IFC (TS-076) pendente no insumo | Cliente próprio (interface de usuário) | não informada no insumo; confirmar antes de embutir ou copiar | **parcial** | Fora do caminho crítico da v1: a plataforma terá interface própria e o ato de aplicar proposta no modelo é do versionamento VTX (VTX-151). O que se aproveita é o desenho dos cartões auditados como referência; TS-076 continua item tek, não pré-requisito da v1 |
| Elementos paramétricos (lajes, vigas, pilares) | Lacuna tek declarada no insumo | — | — | **ausente** | Não existe em repositório tek no insumo. A v1 modela com as receitas VTX (VTX-145) e funções de domínio (VTX-146); paramétricos tek são adaptação pós-VTX ou tarefa nova decidida pelo Samuel |
| Diff de IFC | Nenhum repositório tek tinha diff no insumo | — | — | **ausente** | Fica com a VTX por decisão registrada: identidade por GlobalId, diff semântico e merge são da VTX-151; prova visual e desempenho, da VTX-152 |
| Quantitativos, preços e 4D (tek) | Lacuna tek declarada (D-011 tek-token no insumo) | — | — | **ausente** | Quantitativos e memoriais a partir do IFC são construídos na VTX (VTX-159); preços e 4D não entram na v1 por este inventário e exigiriam decisão própria |

Resumo da v1: **1 pronta** (tek-calc, por consumo MCP), **4 parciais**
(tek-docs, tek-catalog, tek-model, tek-studio) e **3 ausentes**
(paramétricos, diff tek, quantitativos/preços/4D tek). Nenhuma parcial
ou ausente bloqueia a v1, porque cada uma tem caminho VTX nomeado ou
está fora do escopo da v1; o que elas bloqueiam é a promessa de
reaproveitar a Tekto além do tek-calc sem trabalho novo.

## 4. Exemplos de uso na v1

- **Cálculo pela IA:** a plataforma chama uma ferramenta do tek-calc via
  MCP, recebe JSON com unidades, valida a unidade na borda e registra
  pedido, resposta e versão do modelo — sem copiar a fórmula.
- **Consulta a norma/modelo:** enquanto o pipeline de indexação não
  existe, o agente lê o Markdown do tek-docs como referência e cita o
  arquivo; não cola texto de norma em documento da plataforma.
- **Validação IDS:** a v1 usa as receitas da VTX-145; o `validar.py` do
  tek-catalog é referência de comportamento, não dependência importada.

## 5. Checklist para rever este inventário

- [ ] Reconfirmar com o Eng (ou nos repositórios tek) maturidade e
      interface de cada ferramenta e datar a nova conferência; número
      sem data nova não atualiza esta tabela.
- [ ] Registrar a licença de cada repositório tek antes de qualquer
      cópia, embutimento ou redistribuição; consumo por interface
      continua sem cópia.
- [ ] Ligar TC-127 e TD-086 à ferramenta correspondente quando o Eng
      passar o mapeamento (o mestre registra os ids sem dizer de qual
      repositório tek cada um é; este inventário não chuta).
- [ ] Ao integrar o tek-calc, fixar o contrato esperado (campos e
      unidades) em teste do lado VTX, para a adaptação de JSON estável
      não quebrar a integração em silêncio.
- [ ] Reclassificar uma linha só com evidência nova nomeada (release,
      pacote instalável, pipeline rodando), nunca por expectativa.

## Fontes

- Insumo datado: [lacunas-vtx.md](../docs/lacunas-vtx.md), seção
  «Inventário Tekto informado pelo Eng (31/10/2026) — insumo da VTX-164».
- Domínio que consome o inventário: [bim-ifc.md](bim-ifc.md) (VTX-143).
- Padrão de chamada das ferramentas pela IA:
  [funções de domínio](../../../knowledge/engenharia/ia/funcoes-de-dominio.md)
  (VTX-146).
- Regras do levantamento (só ferramentas grátis/open-source, licenças
  confirmadas com pin, sem texto de ABNT ou fonte paga):
  [lacunas-vtx.md](../docs/lacunas-vtx.md).
