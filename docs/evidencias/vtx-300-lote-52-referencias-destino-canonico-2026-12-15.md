# VTX-300 — detectar referências com destino canônico duplicado (lote 52)

Data: 15/12/2026  
Base exata: `52ce73d78c15baa032e502ab298699f3c01c400e` (main após o lote 51 no PR #448).

## Escopo

Incremento disjunto dos lotes 50–51. O validador passa a detectar referências distintas textualmente que, após resolução segura, apontam para o mesmo arquivo dentro do repositório. Exemplo coberto: `docs/arquivo.md` e `docs/sub/../arquivo.md`.

A detecção ocorre somente depois da resolução, da verificação de confinamento e da confirmação de que o destino é arquivo. Assim, caminhos externos continuam recebendo o diagnóstico específico de confinamento; destinos inexistentes continuam como referências quebradas; referências válidas posteriores continuam sendo processadas. A duplicidade textual exata mantém o diagnóstico legado do lote 50.

## Arquivos

- `scripts/validar_catalogo.py`: conjunto de destinos canônicos já verificados por registro documental; sinaliza uma segunda referência ao mesmo destino resolvido.
- `tests/test_vtx300_lote52.py`: fixture temporária sintética com dois caminhos equivalentes, repetição textual exata e uma referência válida independente posterior.
- Esta evidência: escopo, método, verificação e limites.

## Verificação

O teste dedicado foi executado localmente em cópia de trabalho isolada: 1 teste, aprovado. As asserções confirmam um diagnóstico de duplicidade por destino canônico, preservação do diagnóstico textual exato, ausência de referência quebrada e processamento da referência válida independente.

A execução local completa do conjunto do repositório e o CI integral ainda precisam ser confirmados na HEAD final exata do PR. Não se declara CI verde antes do resultado do GitHub Actions.

## Limites

- Nenhuma alteração em `knowledge/catalogo.yaml`, matriz, documentos-fonte, INDEX, ROADMAP ou backlog.
- Nenhuma referência real do catálogo foi promovida, removida ou reclassificada.
- Não infere curadoria, maturidade, proprietário ou datas de revisão.
- Fixtures exclusivamente sintéticas; sem leitura ou alteração de documentos de clientes.
- Sem A2, custo, deploy, contas, credenciais, segredos, dados pessoais, permissões ou publicação operacional.
- VTX-300 permanece parcial; este lote não constitui auditoria nem aceite do conteúdo catalogado.
- Produtor não mescla e não usa auto-merge.

## Checklist

- [x] Branch criada diretamente da base exata informada.
- [x] Incremento disjunto dos lotes 50–51.
- [x] Implementação e teste dedicado.
- [x] Teste dedicado executado localmente (1 aprovado).
- [ ] Suíte local completa.
- [ ] CI integral verde na HEAD final exata.
- [ ] Revisão independente na HEAD final exata.
- [x] Produtor não mescla.
