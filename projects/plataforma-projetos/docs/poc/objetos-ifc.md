# Prova de risco VTX-152 — partes 1, 2 e 3 (lado That Open): camada de objetos sobre o IFC (Postgres), diff, volta só com alterados, desempenho 3D, endurecimento da ida e volta e pós-condição completa

> Status: **partes 1 e 2 de 3 concluídas e lado That Open da parte 3 medido, VTX-152 em andamento (parcial nomeada).** Parte 2 em 2026-12-16; parte 3 (lado That Open) em 2026-12-17, §8; endurecimento da ida e volta em 2026-12-17, §9; pós-condição completa em 2026-12-17, §10; restante da parte 3 nomeado na §7. Medido em 31/10/2026 numa máquina de 8 vCPU / 15 GB (2 GB livres), Python 3.13, IfcOpenShell 0.9.0.post1, PostgreSQL 17.11 local. Decisão de origem: VTX-151 §7.1 ([versionamento-ifc.md](../../../../knowledge/engenharia/bim/versionamento-ifc.md)).

## 1. O que foi testado
O IFC aprovado de cada versão continua sendo a fonte da verdade (arquivo fechado com hash). A partir dele geramos **um objeto JSON por elemento**, guardado em Postgres `jsonb`, que é a camada de trabalho da IA e do visualizador. Edições feitas nessa camada voltam ao IFC base aplicando só a diferença, e o resultado é a próxima versão.

Código: [objetos.py](../../../../core/vtx_ifc/objetos.py) (`extrair`, `aplicar`), medição em [medir_objetos.py](../../../../.cursor/skills/ifc-python/medir_objetos.py), 6 testes em [test_objetos_ifc.py](../../../../tests/test_objetos_ifc.py).

Objeto: `globalid`, `classe`, `nome`, `tipo`, `psets` (da instância), `qtos`, `materiais`, `andar`, `grupos`. Editáveis: nome, psets, andar, grupos e tipo. Somente leitura (erro `campo_somente_leitura`): classe, materiais e qtos.

## 2. Critério de aceite × resultado
| Critério (notas da VTX-152) | Resultado |
|---|---|
| Ida e volta preserva GlobalId, classe e tipo | ✅ teste idempotente: `extrair(aplicar(extrair(f)))` igual ao original após gravar e reabrir |
| Psets preservados e editáveis | ✅ criar, editar e remover propriedade (remoção = `None` no `edit_pset`) |
| Material | ✅ lido (camadas, constituintes, perfis, lista; herdado do tipo); edição fica fora da camada |
| Relações: andar, tipo, grupos | ✅ mudança de andar e de grupo volta ao IFC |
| IDS / validador | ✅ `exemplo.ids` aprova após completar `IsExternal` e reprova após removê-lo; `ifcopenshell.validate` sem erros |
| Modelo do tek-model | ✅ `catalogo_parede_exemplo.ifc` (só tipo, 3 camadas) extrai materiais e Pset do tipo |
| Modelo real grande | ⏳ ainda sintético (itens TM-261/TM-264 do Eng pendentes) |

## 3. Números (modelo sintético: paredes, 10 andares, 5 tipos, 10 grupos; v2 = 1% editado + 101 edições em SQL)
| Etapa | 2.000 paredes (2,1 MB) | 20.000 paredes (22,2 MB) |
|---|---|---|
| Abrir IFC | 0,06 s | 0,82 s |
| Extrair objetos | 0,16 s | 1,67 s |
| Carga `COPY` (2 versões) + índice GIN | 44 ms | 432 ms |
| Consulta "paredes externas do Pav 2" (`@>`) | 0,7 ms | 3,3 ms |
| Contagem por andar | 0,8 ms | 7,6 ms |
| Busca por GlobalId | 0,1 ms | 0,3 ms |
| Editar 1 / 100 objetos | 0,7 / 2,1 ms | 0,7 / 2,0 ms |
| Diff v1×v2 em SQL | 3,2 ms | 26,4 ms |
| Tamanho da tabela (2 versões) | 2,9 MB | 24 MB |
| Volta ao IFC (ler todos, aplicar, gravar) | 0,31 s | 3,43 s |
| Diff IFC v1×v2 por GlobalId (conferência) | 0,28 s (120 alterados = SQL) | 3,21 s (299 = SQL) |

Leitura: consultas e edições da IA ficam na casa de milissegundos mesmo com 20 mil elementos. O gargalo é a volta ao IFC, que hoje relê todos os objetos. Mandar só os alterados (o diff SQL já os entrega) reduz isso para o custo das edições. Gerar o modelo pela API levou 186 s com 20 mil paredes; é custo do gerador sintético, não da camada.

## 4. Achado de bug
`receitas.validar_ids` abria o IFC dentro de `validate()`. O arquivo era coletado da memória antes do relatório, que então falhava com `Instance #n not found` sempre que havia elemento aprovado com tipo. Agora a referência fica viva até o fim; o teste de IDS cobre o caso.

## 5. Decisão parcial
**Índice próprio no Postgres: viável** para o MVP como camada de trabalho (consultas e edições em ms, diff em SQL igual ao diff no IFC, sem serviço extra nem custo). Ainda não comparado com o Speckle.

## 6. Parte 2 (2026-12-16): diff semântico e volta só com os alterados

Fecha o item «volta ao IFC só com os objetos alterados» que a parte 1 deixou
aberto, com modelo **sintético nomeado como tal** — nenhum número daqui é de
modelo real. Código: [diff_objetos.py](../../../../core/vtx_ifc/diff_objetos.py)
(contrato puro, sem IfcOpenShell) e `objetos.aplicar_diferenca`; testes em
[test_diff_objetos_ifc.py](../../../../tests/test_diff_objetos_ifc.py) (6 puros)
e [test_objetos_ifc.py](../../../../tests/test_objetos_ifc.py) (3 de integração
com IfcOpenShell no CI). Evidência:
[vtx-152-parte2-diff-volta-alterados-2026-12-16.md](../../../../docs/evidencias/vtx-152-parte2-diff-volta-alterados-2026-12-16.md).

- `diferenca(antes, depois)` compara dois snapshots completos de
  `objetos.extrair` por GlobalId e devolve adicionados, removidos, alterados
  com os campos mudados, contagem de inalterados e `destaque` (GlobalIds por
  categoria) — a lista que o visualizador consome para o diff visual.
  Snapshot malformado (duplicado, campo desconhecido/ausente, GlobalId
  inválido) devolve erros e nenhum diff parcial.
- `aplicar_diferenca(f, antes, depois)` manda para `aplicar` **só** os
  objetos alterados e reporta `enviados`; adicionado/removido recusa o lote
  inteiro sem mutar (`criacao_exclusao_fora_da_camada`) — criação continua
  pelas funções de domínio
  ([funcoes-de-dominio.md](../../../../knowledge/engenharia/ia/funcoes-de-dominio.md)).
- Medição local sintética (Python 3.12, 1% alterado): diff de 2.000 objetos
  em 7,2 ms (20 alterados; 5.255 bytes a enviar contra 526.223 do snapshot) e
  de 20.000 em 87,1 ms (200 alterados; 52.755 contra 5.282.223 bytes). A
  volta ao IFC deixa de reler a versão inteira: o custo passa a ser o das
  edições, como a parte 1 previu.

## 7. Falta (parte 3 de 3, mantém a VTX-152 em andamento)
- [ ] Speckle hospedado por nós (Apache-2.0): precisa de Docker e de imagens aprovadas/pinadas; medir as mesmas consultas e a ida e volta. Dono: ambiente com Docker aprovado por Samuel (imagens por digest, sem custo/publicação).
- [x] Fluidez 3D e diff visual no navegador, lado That Open: medido em 2026-12-17 (§8). A comparação com o visualizador do Speckle segue pendente junto do item acima.
- [ ] Repetir com modelos reais do Eng (TM-261/TM-264: critério de campos e modelos do tek-catalog/tek-model) e com o validador do tek-catalog (TK-032), e só então a decisão final viável/não viável do aceite. Dono: Eng (modelos/critério) e tek-catalog (validador).

## 8. Parte 3, lado That Open (2026-12-17): desempenho 3D e diff visual em escala sintética

Fecha a metade executável da parte 3 sem Docker nem modelo real: o harness
e2e da VTX-144 (navegador real headless no job `ifc-web`, WASM/Worker do
próprio domínio, nenhuma requisição externa) agora também gera um IFC4
**sintético nomeado como tal** de 2.000 e de 10.000 paredes
([gerar-modelo-sintetico.mjs](../../../../.cursor/skills/ifc-web/e2e/gerar-modelo-sintetico.mjs),
determinístico, GlobalId por índice), carrega no That Open/Fragments,
aplica o diff visual por GlobalId nas três categorias da parte 2
(alterados âmbar, adicionados verde, removidos vermelho; 1% cada,
disjuntas) e mede a órbita da câmera por 60 quadros
(`requestAnimationFrame`). Evidência:
[vtx-152-parte3-thatopen-desempenho-diff-2026-12-17.md](../../../../docs/evidencias/vtx-152-parte3-thatopen-desempenho-diff-2026-12-17.md).

O que o harness reprova (fail-closed, em
[executar.mjs](../../../../.cursor/skills/ifc-web/e2e/executar.mjs)): escala
ausente, carga sem evidência, qualquer categoria destacando menos que o
esperado, menos de 30 quadros de órbita, p95 de quadro acima de 1.000 ms
(travamento) ou desenho/pixels sem as cores do diff. Os números de cada
execução (geração, carga, diff visual, média/p95/máximo de quadro, fps,
chamadas e triângulos) saem no JSON do harness no log do job `ifc-web`;
não são copiados para cá porque variam por máquina. Limite nomeado: o CI
renderiza por software (SwiftShader, sem GPU), então a fluidez medida é
piso de desempenho do caminho That Open, não a experiência no aparelho do
usuário nem comparação com o Speckle — essas seguem na §7 com donos.

## 9. Endurecimento da ida e volta (2026-12-17): remoção explícita e snapshot tipado

Auditoria adversarial sintética sobre as partes 1 e 2 encontrou edições que
o diff apontava, a volta reportava como sucesso e o IFC ignorava — o pior
modo de falha para uma camada de trabalho da IA, porque a próxima versão
nasceria divergente do snapshot aprovado sem nenhum erro:

- **Remoção ignorada:** `andar: null`, `tipo: null` e Pset inteiro ausente
  do snapshot novo não removiam nada (`aplicar` só tratava referência não
  nula e iterava os Psets presentes). Agora campo ausente num lote parcial
  continua "não mexer", mas `null` explícito desvincula andar/tipo
  (`unassign_container`/`unassign_type`), `grupos: []` desvincula grupos e
  Pset ausente do objeto completo é removido (`remove_pset`). Ao trocar ou
  remover o tipo, `materiais` do snapshot novo é consequência da herança,
  não edição de campo somente leitura — sem isso, a troca legítima de tipo
  era recusada pelo material herdado que ela mesma muda.
- **Snapshot sem tipo:** `psets` em texto, `nome` numérico, `andar` em
  texto, classe fora do padrão `Ifc*`, grupo repetido, valor de propriedade
  aninhado ou NaN/Infinity (JSON inválido no `jsonb`) passavam como
  "alterado". O diff agora valida o tipo de cada campo como `extrair` o
  produz e devolve `valor_invalido` sem diff parcial; a propriedade `id`
  é recusada porque `extrair` a esconde (é o id interno do IfcOpenShell).
- **Referência pela metade:** referência com chave extra ou `nome`
  divergente do IFC base era aplicada só pelo GlobalId, ignorando o resto
  em silêncio (snapshot velho renomeando andar/tipo/grupo). Agora recusa
  com `referencia_invalida`, sem mutar o lote.
- **Tipo JSON confundido:** `1`, `1.0` e `true` são valores IFC distintos
  (inteiro, real, booleano), mas o `==` do Python os igualava e a edição
  sumia do diff. A comparação passou a ser sensível ao tipo.

Evidência:
[vtx-152-endurecimento-ida-e-volta-2026-12-17.md](../../../../docs/evidencias/vtx-152-endurecimento-ida-e-volta-2026-12-17.md).
Nada disto fecha o aceite: o restante da parte 3 segue na §7, com donos
(Speckle em Docker aprovado por Samuel, modelos reais do Eng
TM-261/TM-264, validador do tek-catalog TK-032 e decisão final).

## 10. Pós-condição completa da ida e volta (2026-12-17)

Auditoria adversarial sintética sobre as §§6 e 9 encontrou a classe
restante de divergência silenciosa: só `materiais` eram conferidos depois
de aplicar. Os demais campos podiam não bater com o snapshot aprovado e o
lote ainda reportava sucesso — por exemplo, propriedade com valor `null`
(o `edit_pset` interpreta como remoção, então a próxima extração omite a
propriedade em vez de reproduzir o `null` declarado) ou coerção de tipo
da API IFC (inteiro gravado em propriedade real volta como real, e a
comparação sensível ao tipo da §9 passaria a apontar edição fantasma).

- **Pós-condição completa:** após aplicar o lote, cada objeto é
  reextraído do IFC resultante e conferido campo a campo contra o pedido
  (`grupos` como conjunto; referência de lote parcial sem `nome` confere
  só o GlobalId; campo ausente segue "não mexer"). Divergência em
  qualquer campo reverte a transação inteira com `falha_aplicacao`, sem
  ecoar valores — sucesso só quando a ida e volta reproduz o snapshot.
- **Snapshot semântico:** `grupos` reordenados não são edição (relação de
  conjunto; antes destacava no diff visual e enviava objeto sem mudança
  à volta) e referência de snapshot completo exige `nome` como `extrair`
  produz (omitir o nome passava como "alterado" sem mudança real).
- **Texto armazenável:** NUL e surrogate isolado em nome, referência,
  Pset/propriedade, valor ou material são recusados na validação — não
  são armazenáveis no Postgres `jsonb` da camada nem codificáveis em
  UTF-8, então aceitá-los só adiaria a falha para depois do diff.

Evidência:
[vtx-152-pos-condicao-ida-e-volta-2026-12-17.md](../../../../docs/evidencias/vtx-152-pos-condicao-ida-e-volta-2026-12-17.md).
Nada disto fecha o aceite: o restante da parte 3 segue na §7, com donos
(Speckle em Docker aprovado por Samuel, modelos reais do Eng
TM-261/TM-264, validador do tek-catalog TK-032 e decisão final).

## 11. Pset compartilhado e erro sem eco (2026-12-18)

Auditoria adversarial sintética sobre as §§9–10 encontrou efeito fora do
lote: um mesmo `IfcPropertySet` pode definir vários elementos
(`IfcRelDefinesByProperties` com vários `RelatedObjects`, comum em
exportação de ferramenta BIM). Editar ou remover esse Pset pela
ocorrência de um elemento mutaria os outros em silêncio — fora do lote e
fora da pós-condição da §10, que só confere os objetos pedidos.

- **Descompartilhar antes de mutar:** ao editar, o elemento sai da
  relação compartilhada e ganha Pset próprio com os valores pedidos; ao
  remover, só ele sai da relação e os outros mantêm o Pset intacto.
  Pset não compartilhado segue o caminho anterior (`edit_pset`/
  `remove_pset`), sem sobrebloquear a edição legítima.
- **Mesmo nome, duplicado e conjunto de definições:** dois Psets de
  mesmo nome no elemento são tratados todos (o `get_psets` devolve um
  id só); `RelatedObjects` só com o próprio elemento duplicado sai de
  todas as ocorrências (o `remove_pset` tira uma só e o lote revertia
  na pós-condição), sem deixar relação vazia órfã; e Pset dentro de
  conjunto de definições compartilhado ou solo sai sem levar as demais
  definições do elemento nem mutar os outros definidos (o conjunto é
  tipo definido, `IFCPROPERTYSETDEFINITIONSET((...))`, desempacotado
  via `wrappedValue`; o setter do IfcOpenShell não aceita atribuí-lo
  de volta, então ele é desfeito em relações de definição única,
  preservando o Pset para os outros definidos).
- **Erro sem eco:** GlobalId inválido ou nome de campo desconhecido com
  NUL/surrogate isolado (ou valor gigante) era ecoado no erro, que
  também é gravado na camada (`jsonb`/log) e quebraria ao gravar. O erro
  agora traz ausência/contagem, nunca a entrada inválida, e
  controle/ANSI/invisível ecoado é neutralizado.

Evidência:
[vtx-152-pset-compartilhado-2026-12-18.md](../../../../docs/evidencias/vtx-152-pset-compartilhado-2026-12-18.md).
Nada disto fecha o aceite: o restante da parte 3 segue na §7, com donos
(Speckle em Docker aprovado por Samuel, modelos reais do Eng
TM-261/TM-264, validador do tek-catalog TK-032 e decisão final).

## Fontes
- IfcOpenShell `util.element` (get_psets, get_material, get_container, get_type): https://docs.ifcopenshell.org/autoapi/ifcopenshell/util/element/index.html
- `api.pset.edit_pset` (valor `None` remove a propriedade): https://docs.ifcopenshell.org/autoapi/ifcopenshell/api/pset/edit_pset/index.html
- PostgreSQL 17, índices GIN em jsonb (`jsonb_path_ops`, operador `@>`): https://www.postgresql.org/docs/17/datatype-json.html
- Speckle Server (licença): https://github.com/specklesystems/speckle-server
- IfcOpenShell `api.pset.remove_pset`, `api.spatial.unassign_container` e `api.type.unassign_type`: https://docs.ifcopenshell.org/autoapi/ifcopenshell/api/pset/index.html
