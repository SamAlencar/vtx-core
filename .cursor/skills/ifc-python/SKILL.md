---
name: ifc-python
description: Use ao ler, criar, editar ou validar arquivos IFC no backend em Python (IfcOpenShell 0.9 + ifctester/IDS), inclusive para gerar a nova versão (commit) de um modelo a partir de um script da IA ou comparar duas versões por GlobalId.
---

# IFC no backend (IfcOpenShell 0.9)

O código vive no pacote `vtx_ifc` (`core/vtx_ifc/`, `pip install -e .`). Receitas em `vtx_ifc.receitas` (testes: `tests/test_ifc_python.py`, rodam no CI). Domínio (esquemas, Psets, IDS): `projects/plataforma-projetos/conhecimento/bim-ifc.md`.

## Instalação (grátis, LGPL-3.0, só como biblioteca)
`pip install -e .` na raiz do vtx-core (puxa IfcOpenShell 0.9.0.post1 e ifctester 0.9.0, PyPI, Python 3.12+). Não modificar nem redistribuir a biblioteca alterada; usar por import mantém o código da VTX livre de LGPL.

## Receitas
| Tarefa | Função | Observação |
|---|---|---|
| Modelo novo | `criar_modelo(schema="IFC4")` | Projeto, unidade do arquivo mm (a API recebe metro e converte), contexto Body, Site/Edifício/Pavimento. Esquemas aceitos: `IFC2X3`, `IFC4`, `IFC4X3` e `IFC4X3_ADD2` (infraestrutura); outro valor é recusado com `ValueError` antes de criar o arquivo, assim como nome vazio. |
| Parede | `criar_parede(f, nome, comp, esp, alt, psets)` | `IfcWall` (não `IfcWallStandardCase`, obsoleta no IFC4); valida nome não vazio e medidas finitas > 0 (NaN/infinito recusados); modelo sem pavimento ou sem contexto Body falha com mensagem clara, sem criar entidade. |
| Listar | `listar(f, "IfcWall")` | Funciona em IFC2X3, IFC4 e IFC4X3; `by_type` inclui subclasses. |
| Psets | `ler_psets(e)` / `definir_pset(f, e, {...})` | Elemento sem Pset devolve `{}`; herda do tipo. |
| Validar | `validar_ids(ifc, ids, validar_xsd=False)` | IDS 1.0 via ifctester; devolve `aprovado` + falhas por especificação (JSON). Para IDS de terceiros, passe `validar_xsd=True` antes de avaliar requisitos. |
| Tool-calling | `funcoes.chamar(f, nome, args)` / `funcoes.ferramentas()` | Funções de domínio com JSON Schema e erro estruturado (VTX-146); entrada em mm. |
| Comparar | `diff_por_globalid(a, b)` | Adicionados/removidos/alterados (classe, nome, Psets; não geometria), listas ordenadas por GlobalId. Base da VTX-151. |

## Validação IDS e XSD

O XSD IDS 1.0 versionado em `core/vtx_ifc/schemas/ids-1.0.xsd` é cópia sem alteração do arquivo oficial buildingSMART indicado em `schemas/NOTICE.md`. `esquema_ids()` resolve os imports auxiliares por arquivos instalados localmente no pacote `xmlschema`; não precisa baixar os schemas W3C em tempo de validação. `validar_ids(..., validar_xsd=True)` solicita a validação estrutural do XML IDS antes da avaliação dos requisitos pelo ifctester. O padrão `False` mantém o comportamento existente para o IDS interno de exemplo; para IDS recebido de terceiros, prefira `True`.

O contrato automatizado cobre o IDS de exemplo aceito pelo XSD, um XML com elemento não previsto rejeitado pelo XSD e a execução da validação funcional com `validar_xsd=True`. Isso não equivale a certificar todos os arquivos IDS possíveis nem a validar a qualidade semântica das regras de cada projeto.

## Camada de objetos (VTX-152)
`vtx_ifc.objetos`: `extrair(f)` gera um objeto JSON por elemento (globalid, classe, nome, tipo, psets, qtos, materiais, andar, grupos) para Postgres `jsonb` e para a IA; `aplicar(f, objetos)` devolve ao IFC base só o que mudou (nome, psets, andar, grupos, tipo), nunca cria elemento e nunca lança (erros `globalid_inexistente`, `campo_somente_leitura`, `referencia_invalida`). Propriedade ausente no objeto é removida do Pset. Medição: `python .cursor/skills/ifc-python/medir_objetos.py N` (Postgres local). Relatório: `projects/plataforma-projetos/docs/poc/objetos-ifc.md`.

## Regras para agentes
1. Sempre abra com `ifcopenshell.open()` e confira `f.schema` antes de editar; não converta esquema silenciosamente.
2. Edite pelo `ifcopenshell.api.*` (mantém relações e histórico de dono coerentes), não criando entidades cruas, salvo leitura.
3. Script da IA nunca grava por cima: cada execução gera **novo arquivo** (versão/commit) e roda `validar_ids` + `ifcopenshell.validate` antes de aceitar.
4. Preserve `GlobalId` dos elementos existentes; é a identidade do histórico e do diff.
5. Rode scripts gerados pela IA em processo isolado com tempo e memória limitados (o modelo pode ter milhares de elementos).
6. `ids.open(caminho)` não valida o XML contra o XSD por padrão; use `validate=True` ao receber IDS de terceiros.

## Checklist
- [x] XSD IDS 1.0 local aceita o exemplo e rejeita estrutura XML fora do schema (teste automatizado).
- [x] `validar_ids(..., validar_xsd=True)` executado em teste com IDS estruturalmente válido.
- [x] Receitas recusam dimensão NaN/infinita, nome vazio, esquema não suportado e modelo sem pavimento sem efeito colateral; `IFC4X3_ADD2` criado em teste e diff ordenado por GlobalId (testes automatizados).
- [ ] IDS de terceiros de um projeto real revisado e validado; nenhum arquivo de cliente foi usado neste incremento.
- [ ] Cada alteração real de modelo gera novo arquivo, validação IDS e `ifcopenshell.validate` antes do aceite.

## Fontes
- Docs IfcOpenShell 0.9 (API): https://docs.ifcopenshell.org/autoapi/ifcopenshell/api/index.html
- ifctester: https://docs.ifcopenshell.org/ifctester.html
- Licença LGPL-3.0 do IfcOpenShell: https://github.com/IfcOpenShell/IfcOpenShell/blob/v0.8.0/COPYING.LESSER
- Exemplo tek usado como referência (não copiado): `tekto-model/exemplos/ifcopenshell/parede_generica.py` (TM-258); IDS por categoria: `tek-catalog/ids/` (TK-007).
