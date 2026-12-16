# Funções de domínio para tool-calling da IA

> VTX-146 · 31/10/2026 · Revisão de aceite: 14/12/2026 · Fechamento: 16/12/2026 · Status: concluído com evidência neste pacote, sujeito a CI verde e revisão independente na HEAD exata antes do merge sequencial. Código de referência: `core/vtx_ifc/funcoes.py` (testes: `tests/test_funcoes_dominio.py`; evidência: `docs/evidencias/vtx-146-fechamento-2026-12-16.md`).

## 1. Por que
Gerar script IfcOpenShell a cada pedido é lento (muitos tokens), difícil de revisar e arriscado de executar. Com funções de domínio a IA só **escolhe uma função e preenche parâmetros JSON**; o código determinístico, testado e versionado faz o resto. Script livre fica como exceção (regra 5 da skill `ifc-python`: processo isolado, nova versão, validação).

| | Script gerado | Função de domínio |
|---|---|---|
| Tokens por pedido | centenas a milhares | dezenas (nome + parâmetros) |
| Revisão | ler código | ler JSON com nomes do domínio |
| Erro | exceção Python crua | `{codigo, campo, mensagem}` que a IA entende e corrige |
| Teste | por pedido, impossível | uma vez, no CI |

Isso também ataca a lentidão de geração que o Samuel apontou: menos saída da IA por pedido, antes de pensar em modelo especializado.

## 2. Contrato
1. **Catálogo** `ferramentas()` → lista `{name, description, input_schema, x-versao-esquema}`; mesmo formato serve à API da Anthropic (`input_schema`), à OpenAI (`parameters`) e a ferramentas MCP (`inputSchema`).
2. **Entrada** em JSON Schema 2020-12, com `additionalProperties: false`, limites (`exclusiveMinimum`, `maximum`) e unidade **no nome do campo** (`altura_mm`). Medidas em mm, como no Revit e nos itens tek TM-262.
3. **Ponto único** `chamar(modelo, nome, args)`: valida o schema → aplica regras de domínio → executa. **Nunca lança exceção** para quem chama.
4. **Saída** `{"ok": true, "resultado": {"GlobalId": ...}}` ou `{"ok": false, "erro": {"codigo", "campo", "mensagem"}}`.
5. **Versão do esquema** (`VERSAO_ESQUEMA`, semver): mudar campo obrigatório ou unidade = versão maior; o histórico da plataforma grava função + versão + args em cada commit (reproduzível).

| Código | Quando | O que a IA faz |
|---|---|---|
| `PARAMETRO_INVALIDO` | fora do schema (tipo, limite, campo faltando ou extra) | corrige o `campo` e repete |
| `ELEMENTO_NAO_ENCONTRADO` | GlobalId não existe ou é de outra classe | lista elementos e escolhe outro |
| `REGRA_VIOLADA` | regra de domínio (vão maior que a parede) | ajusta ou pergunta ao projetista |
| `FUNCAO_DESCONHECIDA` | nome fora do catálogo | consulta `ferramentas()` |
| `ERRO_INTERNO` | bug nosso | para e reporta; não tenta de novo em loop |

## 3. Exemplo (3 funções testadas)
```python
import funcoes as fn
f = fn.receitas.criar_modelo()
p = fn.chamar(f, "criar_parede", {"nome": "P1", "comprimento_mm": 5000, "espessura_mm": 150, "altura_mm": 2800, "externa": True})
fn.chamar(f, "abrir_vao", {"parede": p["resultado"]["GlobalId"], "largura_mm": 900, "altura_mm": 2100, "peitoril_mm": 0, "posicao_mm": 4500})
# {'ok': False, 'erro': {'codigo': 'REGRA_VIOLADA', 'campo': 'posicao_mm', 'mensagem': 'vão termina em 5.400 m, parede tem 5.000 m'}}
fn.chamar(f, "lancar_pilar", {"nome": "C1", "largura_mm": 200, "profundidade_mm": 400, "altura_mm": -1, "x_mm": 0, "y_mm": 0})
# {'ok': False, 'erro': {'codigo': 'PARAMETRO_INVALIDO', 'campo': 'altura_mm', ...}}
```
Os testes conferem também a geometria gerada (pilar 0,2 × 0,4 × 2,8 m) e `ifcopenshell.validate` sem erros.

## 4. Armadilhas encontradas
- **Unidades:** `ifcopenshell.api.*` recebe metro e grava na unidade do arquivo (mm por padrão em `assign_unit`); entidade criada crua (ex.: `IfcRectangleProfileDef`) e leitura de geometria estão na unidade do arquivo. Use `ifcopenshell.util.unit.calculate_unit_scale(f)`. O primeiro rascunho criou pilar de 0,2 mm; o teste de geometria pegou. Corrigido também o comentário errado ("metro") em `receitas.py`.
- **Modo estrito da OpenAI** (structured outputs) exige todos os campos em `required`; campo opcional vira `["boolean", "null"]`. Anthropic e MCP aceitam opcional normal.
- Validar de novo no servidor mesmo com modo estrito: o schema da IA não substitui `chamar()`.
- Regra de domínio ≠ norma: aqui só geometria coerente; verificação normativa vem do tek-calc (TC-126/127) e o projetista revisa e assina.

## 5. Como adicionar uma função
1. Teste falhando em `tests/test_funcoes_dominio.py` (caso ok + um erro de schema + um de regra).
2. Função `_nome(f, args) -> dict` que usa `receitas.py`; erros de domínio via `ErroDominio`.
3. Entrada em `FUNCOES` com `descricao` (uma frase, verbo no imperativo, diz o referencial) e `schema`.
4. Rodar `python -m unittest discover -s tests`; subir `VERSAO_ESQUEMA` se mudou contrato.

## 6. Dependências tek (VTX-F13)
TC-126 (schema JSON estável das ferramentas MCP do tek-calc), TC-127 (catálogo) e TM-261 (exemplos IfcOpenShell como funções) ainda **pendentes** em 31/10. Este padrão foi feito sem eles; quando saírem, as funções de cálculo do tek-calc entram no mesmo catálogo pelo formato acima e TM-261/262 podem substituir `_parede`/`_pilar` por import do tekto-model, sem copiar código.

## 7. Checklist
- [x] Schema com `additionalProperties: false`, limites e unidade no nome.
- [x] Erros só pelos 5 códigos; mensagem em pt-BR com valor recebido e limite.
- [x] Teste de geometria/unidade para função que cria elemento.
- [ ] Função + versão + args gravados no commit do modelo (integração posterior; fora deste pacote).

## Fontes
- OpenAI, function calling: https://platform.openai.com/docs/guides/function-calling · structured outputs: https://platform.openai.com/docs/guides/structured-outputs
- Anthropic, tool use: https://docs.anthropic.com/en/docs/agents-and-tools/tool-use/overview
- MCP, tools: https://modelcontextprotocol.io/specification/2025-06-18/server/tools
- JSON Schema 2020-12: https://json-schema.org/draft/2020-12 · jsonschema (MIT): https://python-jsonschema.readthedocs.io/en/stable/
- IfcOpenShell API 0.9: https://docs.ifcopenshell.org/autoapi/ifcopenshell/api/index.html

## 8. Revisão de aceite — 14/12/2026

A implementação existente foi auditada sem recriar o catálogo. A revisão endurece três fronteiras do contrato:

- **Nome da ferramenta:** entrada que não seja texto, inclusive valor não hashable, retorna `FUNCAO_DESCONHECIDA` sem lançar exceção.
- **Schema do catálogo:** `ferramentas()` devolve cópias profundas dos schemas. Um consumidor pode adaptar o JSON para seu provedor sem alterar a validação que `chamar()` executa no servidor.
- **Erro interno:** exceções inesperadas retornam `ERRO_INTERNO` com mensagem genérica. Detalhes da exceção, caminhos locais e conteúdo potencialmente sensível não são devolvidos ao modelo.

Testes adicionais em `tests/test_funcoes_dominio.py` cobrem esses três casos, inclusive tentativa de alterar `additionalProperties` pelo catálogo e verificação de que uma mensagem interna sentinela não vaza. O contrato de sucesso/erro e o catálogo continuam serializáveis em JSON.

**Dependências e limites:** VTX-145 é dependência declarada e permanece em andamento; este trabalho usa `core/vtx_ifc/receitas.py`, mas não declara a VTX-145 concluída. TC-126, TC-127 e TM-261 seguem como dependências externas pendentes no registro original; nenhuma implementação Tek foi copiada ou integrada. Não há conexão com provedor LLM, servidor MCP, execução de código livre, persistência de histórico de chamadas ou aprovação automática de alterações. O versionamento de função + args no commit do modelo permanece responsabilidade da integração posterior.

**Estado do aceite à época:** as três funções existentes (`criar_parede`, `abrir_vao`, `lancar_pilar`) e os testes anteriores foram preservados; o fechamento está na seção 10.

## 9. Limites geométricos do vão — incremento de aceite

Os testes de contrato também verificam as duas dimensões do vão contra a parede: extrapolação horizontal e elevação acima do topo retornam `REGRA_VIOLADA`. A regressão vertical confirma que a rejeição ocorre antes de criar `IfcOpeningElement` ou `IfcRelVoidsElement`. Um GlobalId válido de `IfcColumn` também é rejeitado como alvo de `abrir_vao`, sem criar abertura.

Esses casos cobrem limites geométricos implementados pela função; não demonstram colisões com armaduras/instalações, espessura real de acabamentos, regras normativas, interferência espacial ou validação do projeto. A revisão do projetista continua necessária.

## 10. Fechamento — 16/12/2026

Auditoria do contrato contra o checklist da seção 7 encontrou quatro lacunas, todas reproduzidas antes da correção e fechadas neste pacote (`VERSAO_ESQUEMA` 0.1.0 → 0.2.0, porque os schemas ficaram mais restritos):

- **Número não finito:** `NaN` atravessava a validação — o JSON Schema não expressa "finito" e toda comparação com `NaN` é falsa, então `minimum`/`maximum` não o barravam e o valor chegava à geometria. `chamar()` agora rejeita `NaN`/`Infinity`/`-Infinity` em qualquer campo com `PARAMETRO_INVALIDO` antes do schema, sem criar elemento.
- **Mensagens em pt-BR:** `PARAMETRO_INVALIDO` devolvia a mensagem crua do jsonschema em inglês (ex.: `-1 is less than or equal to the minimum of 0`), contra o checklist. Agora cada erro vira mensagem em pt-BR com campo, valor recebido e limite (ex.: `campo 'altura_mm' deve ser maior que 0; valor recebido: -1`); campo obrigatório ausente e campo extra também apontam o `campo` exato, em vez de `null`.
- **Nome só com espaços:** `"   "` passava em `minLength: 1`. O schema de `nome` ganhou `pattern: \S` (exige ao menos um caractere não-espaço) em `criar_parede` e `lancar_pilar`.
- **Teto em `peitoril_mm`/`posicao_mm`:** eram os únicos campos de medida sem `maximum`. Passaram ao mesmo teto das demais medidas, 100000 mm (100 m); a regra de domínio do vão continua barrando o que não cabe na parede concreta.

Testes novos em `tests/test_funcoes_dominio.py` (13 → 17) cobrem as quatro lacunas, inclusive não-criação de elemento na rejeição e ausência de trechos em inglês nas mensagens. Aceite do mestre — padrão, contrato de erro, testes e exemplo com 3 funções — fica evidenciado em `docs/evidencias/vtx-146-fechamento-2026-12-16.md`.

**Limites preservados:** VTX-145 (dependência declarada) segue aberta e não é declarada concluída por este pacote; TC-126, TC-127 e TM-261 seguem pendências externas que não bloqueiam o padrão; não há conexão com provedor LLM, servidor MCP, execução de código livre nem gravação de função + versão + args no commit do modelo — isso é da integração posterior. Regra de domínio continua não sendo norma: o projetista revisa e assina.
