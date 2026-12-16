# VTX-164 — inventário das ferramentas Tekto para a v1 (2026-12-16)

## Aceite do mestre

«Maturidade, interface (API/CLI), licença e o que falta para entrar na
v1. Aceite: tabela ferramenta × pronta/parcial/ausente», no entregável
`projects/plataforma-projetos/conhecimento/tekto-ferramentas.md`, a
partir do levantamento de 31/10/2026 registrado em
`projects/plataforma-projetos/docs/lacunas-vtx.md`. Dependência VTX-143
com documento de domínio já na main; decisão A2-2026-002 já registrada
liberando a base técnica F13, sem A2 novo.

## Evidência

O entregável classifica as cinco ferramentas do insumo e as três
lacunas declaradas, com critério explícito de pronta/parcial/ausente
sempre para a v1 da plataforma:

| Ferramenta | v1 |
|---|---|
| tek-calc (MCP, 51 ferramentas NBR 6118, JSON com unidades, ~800 testes no insumo) | pronta (consumo MCP; falta só integração VTX-146/VTX-159) |
| tek-docs (Markdown de índices de normas e modelos) | parcial (falta pipeline de indexação/RAG VTX) |
| tek-catalog (`ifc_base.py`, IDS via ifctester) | parcial (empacotamento pendente; VTX-145 já cobre a v1) |
| tek-model (exemplos IfcOpenShell, `conhecimento.json`, aprovação) | parcial (referência VTX-143/VTX-151, sem interface estável) |
| tek-studio (cliente MCP, cartões auditados, TS-076 pendente) | parcial (fora do caminho crítico da v1) |
| Elementos paramétricos, diff de IFC tek, quantitativos/preços/4D tek | ausentes (caminho VTX nomeado ou fora da v1) |

`tests/test_tekto_ferramentas.py` (7 testes, verdes localmente no
arquivo novo; suíte completa e ruff pelo CI) confere por contrato:
tabela com as 8 linhas do insumo, maturidade/interface/licença/
pendência em cada linha, resumo 1 pronta + 4 parciais + 3 ausentes
batendo com a tabela, licença nunca presumida, fonte datada de
31/10/2026 presente no insumo, decisões e itens tek (TC-127, TD-086,
TS-076) registrados sem mapeamento chutado e links internos existentes.

## Limites fora do aceite

- Os repositórios tek **não** foram reverificados: maturidade e números
  são do insumo do Eng de 31/10/2026, e o documento manda datar uma
  nova conferência antes de atualizar qualquer linha.
- A licença de nenhum repositório tek consta do insumo; o inventário a
  registra como «não informada» e a torna pendência obrigatória antes
  de embutir, copiar ou redistribuir. O consumo por interface, sem
  cópia, é a regra registrada da divisão Tekto/VTX.
- TC-127 e TD-086 constam do mestre sem mapeamento por ferramenta; o
  inventário não chuta a correspondência.
- Integração real do tek-calc (contrato JSON, unidades na borda) é
  trabalho das tarefas consumidoras (VTX-146/VTX-159), não deste
  inventário; nenhum servidor MCP foi chamado.

Sem A2 novo (A2-2026-002 já registrada), custo, conta, segredo, dado
pessoal ou publicação. VTX-164 concluída com evidência, sujeita a CI
verde e veredito independente na HEAD final exata antes do merge
sequencial. ROADMAP somente pelo gerador oficial
`scripts/gerar_roadmap.py` no mesmo diff ou, se a paridade falhar, pelo
revisor com o gerador. Produtor não mescla.
