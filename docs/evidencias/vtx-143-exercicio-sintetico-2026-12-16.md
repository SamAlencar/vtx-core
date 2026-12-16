# Exercício sintético e evidência de fechamento — VTX-143

Data: 2026-12-16
Documento aplicado: `projects/plataforma-projetos/conhecimento/bim-ifc.md`
(seções 2, 4, 5, 7, 9 e 10).

## Caso sintético

Arquivo fictício `modelo-sintetico.ifc`, sem dado real, com cabeçalho:

```text
FILE_SCHEMA(('IFC4'));
```

Entidades declaradas no caso: `IfcWall` (com `Pset_WallCommon`),
`IfcPipeSegment`, `IfcTask` e uma alegação de `IfcAlignment`. Nenhum arquivo
real foi processado; o exercício aplica as regras do documento ao caso e
registra a decisão esperada em cada passo.

## Passo 1 — FILE_SCHEMA antes de interpretar

- O esquema é **IFC4**, lido do `FILE_SCHEMA` (seção 2). A extensão `.ifc`
  indica a codificação STEP/SPF, mas não identifica o esquema; nome de
  arquivo e disciplina também não.
- Consequência: só se presumem entidades e atributos do IFC4. Recurso de
  IFC4.3 (`IFC4X3_ADD2`) não é presumido, e não se converte o arquivo
  automaticamente para IFC4.3; o original é preservado.

## Passo 2 — Disciplina/entidade pelo mapa da seção 4

| Entidade do caso | Disciplina no mapa | Decisão no esquema IFC4 |
|---|---|---|
| `IfcWall` | Arquitetura | Aceita para interpretação; existência em IFC4 já coberta pela amostra automatizada do documento. |
| `IfcPipeSegment` | Hidrossanitário e incêndio | Aceita para interpretação; existência em IFC4 já coberta pela amostra automatizada (não presumida em IFC2X3). |
| `IfcTask` | Gestão e planejamento | Aceita para interpretação como entidade de planejamento do mapa; conferir atributos no esquema declarado antes de processar. |
| `IfcAlignment` | Infraestrutura e terraplenagem (IFC4.3) | **Não presumir em IFC4**: sinalizar como não mapeado no esquema declarado, preservar o dado original e pedir reexportação em `IFC4X3_ADD2` ou retirada da alegação; nunca inventar equivalência. |

Identidade: `IfcWall` deriva de `IfcRoot` e carrega `GlobalId` (seções 3 e
10), utilizável como chave de correspondência e referência de tópico BCF,
sem presumir estabilidade após reexportação. Nem toda entidade IFC deriva de
`IfcRoot`; verificar o esquema caso a caso.

## Passo 3 — Camada de validação de cada verificação

| Verificação do caso | Camada correta | O que ela não prova |
|---|---|---|
| Arquivo STEP/SPF legível e `FILE_SCHEMA` presente | Sintaxe | Não prova conformidade das entidades com o esquema. |
| `IfcWall`/`IfcPipeSegment` existem em IFC4; `IfcAlignment` não é presumido | Esquema IFC declarado | Não prova requisitos de informação nem geometria. |
| `IfcWall` deve trazer `Pset_WallCommon` com a propriedade exigida | IDS (facetas Entity + Property) | IDS não substitui validação sintática/esquema nem verifica geometria ou clash. |
| Parede não colide com o tubo | Geometria/clash, método próprio | Não é coberto por IDS nem pela validação de esquema. |
| Comentário de coordenação sobre a parede | BCF, referenciando o `GlobalId` | Referenciar BCF não implementa nem valida toda a BCF-API. |

## Resultado do exercício

- Aprovado para interpretação: `IfcWall` (Arquitetura) e `IfcPipeSegment`
  (Hidrossanitário e incêndio) em IFC4, com requisito de informação
  verificável por IDS e coordenação por BCF via `GlobalId`.
- Sinalizado sem equivalência inventada: `IfcAlignment` alegado num arquivo
  IFC4; o caminho correto é reexportação em `IFC4X3_ADD2` ou retirada da
  alegação, preservando o original.
- Camadas mantidas distintas: sintaxe STEP/SPF, esquema, IDS e geometria
  respondem perguntas diferentes (seções 5, 7 e 9).

## Fechamento do aceite da VTX-143

| Critério do mestre | Evidência | Estado |
|---|---|---|
| Glossário | Seção 10 completa, incluindo STEP/SPF e IfcRoot, agora sob teste de contrato | Coberto |
| Mapa de entidades por disciplina | Seção 4 com a linha Gestão e planejamento dentro da tabela (linha em branco que a quebrava removida) e este exercício aplicado | Coberto |
| Links de fontes | Seção 11, buildingSMART/ISO/IfcOpenShell/That Open, sob teste | Coberto |
| Dependência VTX-130 e liberação A2-2026-002 | Teste lê o backlog; A2-2026-002 já registrada em `backlog/decisoes.yaml`, sem A2 novo | Coberto |
| Aplicação exercitada | Este caso sintético FILE_SCHEMA → disciplina/entidade → camada de validação, com testes de consistência em `tests/test_bim_ifc_doc.py` | Coberto |

## Limites

Exercício sintético e testes documentais/de consistência: não validam
arquivo IFC real, conformidade de exportador/visualizador, interoperabilidade
entre ferramentas, certificação nem conteúdo de norma paga. Implementação de
visualização (VTX-144), backend/validação (VTX-145), BCF (VTX-157) e
quantitativos (VTX-159) seguem nas tarefas próprias. Sem custo, conta,
segredo, dado pessoal ou publicação. VTX-143 concluído com evidência;
revisão independente e CI na HEAD exata do PR de fechamento são o gate de
merge, sem o produtor mesclar o próprio PR.
