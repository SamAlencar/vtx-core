# Domínio BIM/IFC — base para a plataforma-projetos

> VTX-143 · revisão 16/12/2026 · síntese técnica em pt-BR baseada em especificações e documentação pública da buildingSMART e dos projetos open-source relacionados. Não reproduz texto de normas ABNT/ISO nem conteúdo de fonte paga.

## 1. Objetivo e limites

A plataforma trata o IFC como formato de intercâmbio do modelo e dos seus dados, não como substituto universal dos arquivos nativos de autoria. A base BIM/openBIM permite que ferramentas diferentes troquem informação estruturada, preservando a rastreabilidade do modelo.

Este documento estabelece vocabulário e conceitos para as tarefas seguintes: visualização no navegador (VTX-144), processamento/validação no backend (VTX-145), versionamento e diff (VTX-151/152), colaboração BCF (VTX-157) e quantitativos (VTX-159). Não implementa essas capacidades nem declara seus critérios atendidos.

## 2. IFC: versões, formatos e compatibilidade

| Família | Identificador/esquema | Situação e uso de referência |
|---|---|---|
| IFC2x3 | `IFC2X3` (2.3.0.1 / TC1) | Versão oficial legada ainda encontrada em intercâmbios existentes. Tratar como entrada de compatibilidade; não presumir recursos de versões posteriores. |
| IFC4 | `IFC4` (4.0.2.1 / ADD2 TC1) | Versão oficial para intercâmbio de edifícios. Verificar a MVD e a implementação do software de origem. |
| IFC4.3 | `IFC4X3_ADD2` (4.3.2.0) | Versão oficial atual, publicada como ISO 16739-1:2024. Amplia a cobertura para infraestrutura, incluindo pontes, estradas, ferrovias, hidrovias e instalações portuárias. |

A identificação do esquema deve vir do cabeçalho `FILE_SCHEMA` do arquivo. Não inferir a versão pela extensão, pelo nome do arquivo ou pela disciplina. A presença de uma entidade depende do esquema declarado: uma entidade de infraestrutura do IFC4.3 não pode ser presumida em IFC4 ou IFC2X3.

O formato de intercâmbio prevalente é `.ifc` (STEP Physical File Format). Também existem codificações como IFCXML e IFCZIP; suporte efetivo depende das ferramentas envolvidas. O IFC4.3 mantém documentação e definições oficiais publicadas pela buildingSMART. IFC4.4 e IFC5 aparecem como desenvolvimento, não como baseline de produção deste documento.

**Regra de compatibilidade:** detectar o esquema, validar a sintaxe e a conformidade com o esquema antes de interpretar entidades ou propriedades; preservar o arquivo original; conversões devem ser explícitas, rastreáveis e verificadas quanto a perdas. Não converter automaticamente todo arquivo para IFC4.3.

## 3. Estrutura e identidade do modelo

- **Projeto e contexto espacial:** `IfcProject`, `IfcSite`, `IfcBuilding`, `IfcBuildingStorey` e `IfcSpace`; em IFC4.3 há estruturas específicas de instalações e infraestrutura. Relações como `IfcRelAggregates` organizam hierarquias.
- **Contenção espacial:** `IfcRelContainedInSpatialStructure` relaciona produtos a estruturas espaciais, por exemplo elementos a pavimentos.
- **Tipos e ocorrências:** entidades de tipo (por exemplo, `IfcWallType`) descrevem definições reutilizáveis; ocorrências representam elementos no modelo. `PredefinedType` e `ObjectType` devem ser interpretados conforme o esquema.
- **Propriedades e quantidades:** `IfcPropertySet` agrupa propriedades (Psets); `IfcElementQuantity` agrupa quantidades (Qto). Exemplos conhecidos incluem `Pset_WallCommon` e `Qto_WallBaseQuantities`; disponibilidade e conteúdo dependem do elemento, da versão e da especificação de troca.
- **Materiais e aberturas:** relações associam materiais aos produtos; aberturas e elementos que as preenchem são representados por entidades e relações próprias.
- **Classificação:** referências de classificação podem conectar elementos a sistemas externos, incluindo vocabulários publicados no bSDD.

Entidades derivadas de `IfcRoot` possuem `GlobalId`, identificador usado para referenciar objetos entre entregas. Para comparação de versões, o GlobalId é uma chave útil, mas sua estabilidade depende do exportador e do fluxo de autoria: não presumir que dois objetos equivalentes manterão o mesmo identificador após qualquer reexportação.

## 4. Mapa representativo de entidades por disciplina

A tabela é um mapa inicial, não uma lista exaustiva nem uma regra de validação. Antes de processar uma entidade, conferir sua existência e aplicabilidade no esquema declarado pelo arquivo.

| Disciplina/uso | Exemplos de entidades |
|---|---|
| Arquitetura | `IfcWall`, `IfcSlab`, `IfcRoof`, `IfcDoor`, `IfcWindow`, `IfcStair`, `IfcRamp`, `IfcCovering`, `IfcCurtainWall`, `IfcRailing`, `IfcSpace` |
| Estruturas | `IfcBeam`, `IfcColumn`, `IfcFooting`, `IfcPile`, `IfcMember`, `IfcPlate`, `IfcReinforcingBar`; análise estrutural usa entidades próprias |
| Hidrossanitário e incêndio | `IfcPipeSegment`, `IfcPipeFitting`, `IfcValve`, `IfcSanitaryTerminal`, `IfcFireSuppressionTerminal`, `IfcDistributionSystem` |
| Elétrica e SPDA | `IfcCableSegment`, `IfcCableCarrierSegment`, `IfcLightFixture`, `IfcOutlet`, `IfcSwitchingDevice`, `IfcElectricDistributionBoard`, `IfcAlarm` |
| Climatização | `IfcDuctSegment`, `IfcAirTerminal`, `IfcFan`, `IfcAirToAirHeatRecovery` |
| Infraestrutura e terraplenagem (IFC4.3) | `IfcAlignment`, `IfcRoad`, `IfcBridge`, `IfcFacility`, `IfcEarthworksCut`, `IfcEarthworksFill`, `IfcPavement`, `IfcCourse`, `IfcKerb` |
| Gestão e planejamento | `IfcGroup`, `IfcZone`, `IfcTask`, `IfcCostItem`, `IfcGrid`, `IfcAnnotation` |

Amostra automatizada de existência no esquema: o teste de contrato consulta as declarações carregadas pelo IfcOpenShell para IFC2X3, IFC4 e IFC4X3_ADD2. Para IFC2X3, a amostra limita-se a `IfcWall` e `IfcBeam`; as entidades de distribuição `IfcPipeSegment`, `IfcCableSegment` e `IfcDuctSegment` são verificadas em IFC4, não presumidas na versão legada. A amostra não é inventário exaustivo nem prova de suporte de qualquer ferramenta.

Aplicação exercitada deste mapa a um caso sintético (FILE_SCHEMA → disciplina/entidade → camada de validação): [exercício sintético e evidência de fechamento da VTX-143](../../../docs/evidencias/vtx-143-exercicio-sintetico-2026-12-16.md).

Em IFC2X3, partes de instalações podem aparecer por meio de entidades genéricas de fluxo e seus tipos. Uma aplicação deve preservar o dado original e sinalizar informação não mapeada, em vez de inventar uma equivalência.

## 5. IDS: requisitos de informação verificáveis

**Information Delivery Specification (IDS) 1.0** é um padrão buildingSMART aprovado em 2024 para descrever requisitos de informação de forma legível por máquina e verificar modelos IFC. Um arquivo IDS contém especificações; cada especificação define:

1. **Applicability:** quais objetos do modelo estão no escopo.
2. **Requirements:** quais informações esses objetos devem atender.

As seis facetas são:

- **Entity:** classe IFC e, quando aplicável, tipo predefinido.
- **Attribute:** atributo e valor/restrição.
- **Classification:** sistema e código de classificação.
- **Property:** conjunto, propriedade e valor/restrição.
- **Material:** material exigido.
- **PartOf:** relação/participação em outra parte do modelo.

IDS verifica requisitos de informação cobertos pelas facetas. Não substitui validação sintática do arquivo ou do esquema IFC e não verifica, por si só, geometria, clash detection, cálculos dinâmicos, requisitos externos ao modelo ou se o modelo representa o estado construído. Essas verificações exigem outros métodos e ferramentas.

## 6. BCF, MVD e bSDD

- **BCF 3.0 (BIM Collaboration Format):** padrão aberto para tópicos de coordenação, comentários e viewpoints associados ao modelo. Um viewpoint pode registrar câmera, recorte e componentes referenciados por GUID. A plataforma pode usar tópico, comentário e referências a objetos como base de colaboração; isso não equivale a implementar toda a BCF-API ou garantir interoperabilidade sem testes.
- **MVD (Model View Definition):** define uma vista/recorte de implementação do IFC para determinado intercâmbio. É necessário separar a política/visão de implementação publicada na documentação introdutória da lista de MVDs efetivamente publicadas com status final para um esquema:
  - **IFC4.3 ADD2 (IFC4X3_ADD2):** o banco oficial de MVDs da buildingSMART lista como **Final** apenas **Reference View** e **Alignment-based View**. A segunda atende intercâmbios baseados em alinhamentos e é especialmente relevante a infraestrutura. Não classificar Design Transfer View como MVD final/publicada de IFC4.3 ADD2.
  - **Design Transfer View (DTV):** existe documentação histórica e a introdução da documentação IFC4.3 menciona DTV entre níveis da política de implementação. Isso não a torna uma MVD final de IFC4.3 ADD2: o banco oficial de MVDs não a lista entre as MVDs finais desse esquema. A política MVD da buildingSMART também registra que DTV não havia sido amadurecida/liberada e que sua definição precisava seguir processo próprio. A referência concreta encontrada no banco MVD é **IFC4 ADD2 TC1 — Design Transfer View, status Draft**, não IFC4.3 ADD2. Portanto, neste projeto, DTV deve ser tratada como referência histórica/em desenvolvimento, nunca como requisito de conformidade ou suporte certificado para IFC4.3 ADD2.
  - **Regra de implementação:** registrar separadamente esquema IFC, MVD e status/versão da especificação. Para IFC4.3 ADD2, declarar suporte a Reference View e/ou Alignment-based View somente quando houver evidência de implementação e testes da ferramenta; não inferir conformidade apenas por conseguir abrir um arquivo IFC4.3.
- **bSDD (buildingSMART Data Dictionary):** serviço/dicionário para classes, propriedades, classificações e conceitos; pode apoiar vocabulários consistentes e requisitos IDS. A referência a bSDD não significa que a plataforma já tenha integração.

Fontes oficiais específicas para esta distinção:
- buildingSMART — [MVD Database](https://technical.buildingsmart.org/standards/ifc/mvd/mvd-database/): tabela por esquema, nome e status; IFC4.3 ADD2 lista Reference View e Alignment-based View como Final; Design Transfer View aparece em IFC4 ADD2 TC1 como Draft.
- buildingSMART — [MVD policy for IFC4.x (2021), seção 3.1 e seção 4.3](https://www.buildingsmart.org/wp-content/uploads/2021/05/20210425_MVD-policy_IFC4.x.pdf): identifica Design Transfer View como não amadurecida/liberada e sujeita a processo de definição.
- buildingSMART — [introdução da documentação IFC4.3.2.0](https://standards.buildingsmart.org/IFC/RELEASE/IFC4_3/HTML/content/introduction.htm): apresenta a política de níveis de implementação; deve ser lida em conjunto com o banco MVD para não confundir política/visão com MVD final publicada.

## 7. Implicações para a plataforma

1. No recebimento, preservar o original e identificar esquema, formato, unidades e contexto de coordenadas antes de qualquer transformação.
2. Separar validação sintática/esquema, validação de requisitos IDS e verificações geométricas: são camadas distintas.
3. Registrar a versão do esquema, MVD quando declarada, software/exportador quando conhecido e resultado das validações.
4. Usar GlobalId como identificador de correspondência quando estável; tratar mudanças/perdas de GUID como caso explícito de reconciliação, não como prova automática de exclusão e inclusão.
5. Não descartar entidades, propriedades ou relações desconhecidas durante importação/exportação. Informar limitações e preservar o arquivo de origem.
6. Restringir quantitativos a propriedades/quantidades existentes e verificadas; não inferir dimensões ausentes.
7. Manter os padrões abertos como contrato de intercâmbio; bibliotecas e visualizadores são implementações substituíveis, avaliadas separadamente por licença, suporte de esquema e testes.

## 8. Relação com recursos Tekto

O levantamento de lacunas do projeto registra recursos de referência em tek-catalog e tekto-model. A orientação é consumi-los como estão e não copiar/adaptar código nesta tarefa. Integrações, empacotamento, funções de domínio e alterações nos repositórios Tekto pertencem a tarefas próprias e dependências futuras; não são critério para concluir VTX-143.

## 9. Checklist de domínio

- [ ] Identificar `FILE_SCHEMA` antes de interpretar o modelo.
- [ ] Confirmar que cada entidade e atributo é válido no esquema declarado.
- [ ] Distinguir validação de esquema, IDS e validação geométrica.
- [ ] Registrar MVD quando informada pelo produtor.
- [ ] Preservar original, dados desconhecidos e proveniência de conversões.
- [ ] Verificar estabilidade do GlobalId antes de usá-lo como chave de histórico.
- [ ] Associar comentários BCF a referências de objetos sem presumir suporte integral ao padrão.

## 10. Glossário de referência

| Termo | Significado neste documento | Limite de interpretação |
|---|---|---|
| **IFC** | Industry Foundation Classes: esquema e formato aberto para representar e intercambiar dados de ativos construídos. | Abrir um arquivo não comprova conformidade integral nem preservação de todos os dados. |
| **openBIM** | Abordagem de colaboração e intercâmbio baseada em padrões abertos e fluxos interoperáveis. | Não é um produto, visualizador ou garantia automática de interoperabilidade. |
| **STEP / SPF** | Estrutura textual de intercâmbio usada pelo arquivo IFC `.ifc`. | A extensão não identifica, por si só, o esquema; consultar `FILE_SCHEMA`. |
| **IfcRoot** | Superclasse de entidades com identidade global no modelo IFC. | Nem toda entidade IFC deriva de `IfcRoot`; verificar o esquema. |
| **GlobalId** | Identificador global associado a instâncias derivadas de `IfcRoot`. | Pode mudar em reexportações; não presumir estabilidade sem comparar a origem. |
| **Pset** | Property Set: conjunto de propriedades associado a objetos ou tipos. | Nome e conteúdo dependem do esquema, elemento e especificação de troca. |
| **Qto** | Quantity Set: conjunto de quantidades associado a elementos. | Quantidades ausentes não devem ser inferidas a partir de geometria ou de nomes. |
| **IDS** | Information Delivery Specification: especificação legível por máquina para requisitos de informação em modelos IFC. | Não substitui validação sintática/esquema nem verificação geométrica. |
| **BCF** | BIM Collaboration Format: formato aberto para tópicos, comentários e viewpoints de coordenação. | Referenciar BCF não significa implementar ou validar toda a API. |
| **MVD** | Model View Definition: definição de vista/recorte de implementação para um intercâmbio IFC. | Registrar esquema e status publicado; política de implementação não equivale a MVD final. |
| **bSDD** | buildingSMART Data Dictionary: dicionário de conceitos, classificações e propriedades. | A referência ao serviço não implica integração da plataforma. |

O glossário padroniza o vocabulário usado nas tarefas seguintes; não declara implementação, certificação ou compatibilidade de ferramentas.

## 11. Fontes públicas

Fontes oficiais consultadas em 14/12/2026:

- buildingSMART — [Industry Foundation Classes (IFC): versões e visão geral](https://www.buildingsmart.org/standards/bsi-standards/industry-foundation-classes/).
- buildingSMART Technical — [IFC Schema Specifications: releases oficiais e em desenvolvimento](https://technical.buildingsmart.org/standards/ifc/ifc-schema-specifications/).
- buildingSMART Standards — [documentação oficial IFC 4.3.2.0 / IFC4X3_ADD2](https://standards.buildingsmart.org/IFC/RELEASE/IFC4_3/).
- ISO — [ISO 16739-1:2024, catálogo e resumo do escopo](https://www.iso.org/standard/84123.html). A norma integral é paga; este documento não a reproduz.
- buildingSMART — [Information Delivery Specification (IDS)](https://www.buildingsmart.org/standards/bsi-standards/information-delivery-specification-ids/) e [manual/especificação no repositório oficial](https://github.com/buildingSMART/IDS).
- buildingSMART Standards — [BCF 3.0 e versões publicadas](https://standards.buildingsmart.org/).
- buildingSMART — [bSDD](https://github.com/buildingSMART/bSDD).
- IfcOpenShell — [documentação](https://docs.ifcopenshell.org/), [IfcTester/IDS](https://docs.ifcopenshell.org/ifctester.html) e [IfcDiff](https://docs.ifcopenshell.org/ifcdiff.html).
- That Open — [documentação](https://docs.thatopen.com/) e [web-ifc](https://github.com/ThatOpen/engine_web-ifc).
- Contexto do projeto — [lacunas identificadas para a VTX](../docs/lacunas-vtx.md).

`IFC4.3.2.0` é a versão oficial publicada; IFC4.4 e IFC5 aparecem como desenvolvimento nas páginas de releases consultadas. Contagens de entidades foram omitidas porque métricas de classes, tipos e declarações variam conforme o que cada fonte contabiliza.
