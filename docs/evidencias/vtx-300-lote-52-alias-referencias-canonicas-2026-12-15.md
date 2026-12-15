# Evidência VTX-300 — lote 52: aliases canônicos de referências

Data: 15/12/2026  
Base exata: `52ce73d78c15baa032e502ab298699f3c01c400e` (merge do PR #448, lote 51).

## Escopo

O lote 50 já detecta repetição textual idêntica na lista de referências. Este incremento complementa esse contrato: duas grafias distintas que, após resolução pelo sistema de arquivos, apontam para o mesmo destino dentro do repositório são tratadas como referência duplicada.

A verificação mantém o escopo por registro documental: repetir o mesmo destino em registros diferentes não gera duplicidade cruzada. A comparação canônica ocorre somente depois da resolução e da confirmação de confinamento à raiz, preservando o diagnóstico de referências externas.

## Implementação

Arquivo: `scripts/validar_catalogo.py`.

- Cria um conjunto `destinos_vistos` por registro documental.
- Usa o destino absoluto já resolvido por `Path.resolve()` como chave de comparação.
- Ao encontrar destino já visto, registra `referência duplicada` usando a grafia da referência atual e segue para a próxima.
- Registra o destino após a checagem de confinamento; destinos externos continuam recebendo o diagnóstico específico.
- Não altera catálogo YAML, matriz de cobertura, documentos-fonte, INDEX, ROADMAP ou backlog.

## Teste

Arquivo: `tests/test_vtx300_lote52.py`.

Fixture exclusivamente sintética com dois documentos:
- No primeiro, `docs/referencia.md` e `docs/sub/../referencia.md` resolvem para o mesmo arquivo; a segunda grafia deve gerar exatamente um diagnóstico de duplicidade.
- Uma referência distinta válida posterior continua sendo processada sem erro.
- O segundo documento referencia o mesmo arquivo sem receber falso positivo, demonstrando que o conjunto é reiniciado por registro.
- Nenhuma rede, link simbólico, serviço externo, documento real ou dado de cliente é utilizado.

## Verificação pré-push

- [x] Teste executado em harness local isolado com a implementação-base reproduzida do arquivo da base informada: primeiro falhou antes da correção (0 duplicidades detectadas).
- [x] Após a alteração, teste dedicado passou: 1 teste, 0 falhas.
- [x] `python -m compileall -q scripts/validar_catalogo.py tests/test_vtx300_lote52.py` concluído sem erro.
- [ ] Ruff local: não executado; executável `ruff` indisponível no ambiente.
- [ ] Suíte integral e CI na HEAD final: exigir confirmação pelo workflow do PR.
- [ ] Revisão independente na HEAD final exata.

## Limites e governança

- Incremento disjunto dos lotes 49–51: não altera seus arquivos de teste ou evidência.
- Não muda o conteúdo ou o status de curadoria dos registros existentes.
- Sem promoção de curadoria, inferência de maturidade, proprietário ou revisão.
- Sem A2, custo, deploy, contas, credenciais, segredos, dados pessoais, permissões ou publicação operacional.
- VTX-300 permanece parcial.
- Produtor não mescla e não usa auto-merge.
