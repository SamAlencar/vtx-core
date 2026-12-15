# VTX-300 — tipo da coleção de referências validado (lote 44)

Data: 15/12/2026  
Base exata: `eff573628aac109aae0456391e0f40d356f783cd` (main após merge do PR #431, lote 43).

## Escopo

Incremento contratual do validador documental: rejeitar a estrutura incorreta do campo `referencias` sem interromper a execução por exceção. O campo deve ser uma lista; valores escalares, mapas ou nulos são reportados como inconsistência e tratados como coleção vazia para continuidade da validação.

Arquivos do lote:
- `scripts/validar_catalogo.py`: valida o tipo da coleção antes de iterá-la.
- `tests/test_vtx300_lote44.py`: cobre `None`, string, mapa e inteiro em catálogo sintético isolado.

## Limites

- O teste usa diretório temporário e dados sintéticos; não lê nem modifica documentos de clientes.
- Não altera `knowledge/catalogo.yaml`, matriz, documentos-fonte, INDEX, ROADMAP ou backlog.
- Não promove curadoria, maturidade, proprietário ou datas de revisão.
- Incremento disjunto do PR aberto #429 (VTX-293), que não altera esses caminhos.
- Sem A2, custo, deploy, contas, credenciais, segredos, dados pessoais, permissões ou publicação operacional.

## Checklist

- [x] Branch criada diretamente da main informada.
- [x] Contrato explícito para o tipo de `referencias`.
- [x] Teste sintético com quatro tipos inválidos.
- [x] Evidência própria e limites registrados.
- [ ] Teste local e CI integral verde na HEAD exata.
- [ ] Revisão independente na HEAD exata.
- [x] VTX-300 permanece parcial.
- [x] Produtor não mescla.

A mudança melhora a robustez diagnóstica do validador; não constitui auditoria nem aceite do conteúdo dos documentos catalogados.
