# VTX-146 — Funções de domínio para tool-calling: evidência de fechamento (2026-12-16)

Base conferida: `main` em `d03a89288fb27589f23b68baf36273fb3ac09c62`
(80 tarefas pendentes no ROADMAP gerado; pacote iniciado sobre
`28e0c9ce` e ressincronizado conforme a main avançou, sem mudança
nos arquivos de código/documento da VTX-146). Sem branch/PR prévio da VTX-146
nos PRs abertos conferidos pela API. Produtor não mescla o próprio PR; o
fechamento vale com CI verde e veredito independente na HEAD final exata.

## Aceite do mestre, item a item

Aceite registrado em `backlog/projeto.yaml` (VTX-146): a IA chama funções
determinísticas (`criar_parede`, `abrir_vao`, `lancar_pilar`) com parâmetros
em JSON Schema validados, em vez de escrever scripts; padrão, contrato de
erro, testes e exemplo com 3 funções.

| Item do aceite | Evidência |
|---|---|
| Padrão documentado | `knowledge/engenharia/ia/funcoes-de-dominio.md` (contrato, exemplo, armadilhas, como adicionar função, checklist) e entrada no `knowledge/INDEX.md` |
| Catálogo para tool-calling | `ferramentas()` em `core/vtx_ifc/funcoes.py`: `{name, description, input_schema, x-versao-esquema}`, cópia profunda do schema, serializável em JSON (teste `test_catalogo_nao_expoe_schema_mutavel`) |
| Parâmetros validados | JSON Schema 2020-12 com `additionalProperties: false`, limites e unidade no nome do campo; validação no servidor em `chamar()`, único ponto de entrada, que nunca lança exceção |
| Contrato de erro | 5 códigos (`PARAMETRO_INVALIDO`, `ELEMENTO_NAO_ENCONTRADO`, `REGRA_VIOLADA`, `FUNCAO_DESCONHECIDA`, `ERRO_INTERNO`) com `{codigo, campo, mensagem}`; erro interno genérico sem vazar detalhes (teste `test_erro_interno_nao_vaza_detalhes`) |
| Exemplo com 3 funções | `criar_parede`, `abrir_vao` e `lancar_pilar` executando sobre IfcOpenShell, com teste de geometria/unidade do pilar (0,2 × 0,4 × 2,8 m) e limites geométricos do vão nas duas dimensões |
| Testes | `tests/test_funcoes_dominio.py`: 13 testes na base, 17 neste pacote |

## Lacunas fechadas neste pacote

Auditoria contra o checklist do documento (seção 7) reproduziu quatro
lacunas na base conferida, antes de qualquer correção:

| Lacuna reproduzida na base | Correção | Teste novo |
|---|---|---|
| `comprimento_mm: NaN` retornava `ok: true` — o JSON Schema não expressa "finito" e comparação com `NaN` é sempre falsa, então `minimum`/`maximum` não barram | `chamar()` rejeita `NaN`/`Infinity`/`-Infinity` em qualquer campo com `PARAMETRO_INVALIDO` antes do schema, sem criar elemento | `test_numero_nao_finito_e_rejeitado_sem_criar_elemento` |
| Mensagem de `PARAMETRO_INVALIDO` em inglês, crua do jsonschema (ex.: `-1 is less than or equal to the minimum of 0`), contra o checklist pt-BR; campo ausente/extra vinha com `campo: null` | Tradução para pt-BR com campo, valor recebido e limite; ausente/extra apontam o campo exato | `test_mensagens_de_parametro_em_pt_br_com_valor_e_limite` |
| `nome: "   "` passava (`minLength: 1`) e criava parede sem nome útil | `pattern: \S` no schema de `nome` de `criar_parede` e `lancar_pilar` | `test_nome_so_com_espacos_e_rejeitado` |
| `peitoril_mm`/`posicao_mm` sem teto (únicas medidas sem `maximum`); valor absurdo só era barrado depois, pela regra do vão | Mesmo teto das demais medidas: `maximum: 100000` (100 m) | `test_peitoril_e_posicao_tem_teto` |

Os schemas ficaram mais restritos, então `VERSAO_ESQUEMA` sobe de 0.1.0
para 0.2.0. Nenhum campo foi removido, renomeado ou mudou de unidade.

## Reconciliação do backlog

- `backlog/projeto.yaml`: VTX-146 `concluído`, aceite preservado e
  evidência registrada nas notas.
- `backlog/2026-12-16.yaml`: entrada `concluído` da VTX-146 (diário novo
  do dia).
- `knowledge/ROADMAP.md`: regenerado somente pelo gerador oficial
  `scripts/gerar_roadmap.py` no mesmo diff (a VTX-146 sai da lista;
  números finais são os do gerador na HEAD do PR, conferidos pelo teste
  de paridade no CI).

## Limites

- VTX-145, dependência declarada, segue aberta: este pacote usa
  `core/vtx_ifc/receitas.py`, mas não a declara concluída.
- TC-126, TC-127 e TM-261 seguem pendências externas registradas; não
  bloqueiam o padrão e nenhuma implementação Tek foi copiada.
- Sem conexão com provedor LLM, servidor MCP, execução de código livre ou
  gravação de função + versão + args no commit do modelo — integração
  posterior, nomeada no checklist do documento.
- Regra de domínio não é verificação normativa; o projetista revisa e
  assina.
- Sem A2 nova (A2-2026-002 já registrada), custo, conta nova, segredo,
  dado pessoal, publicação ou deploy.
