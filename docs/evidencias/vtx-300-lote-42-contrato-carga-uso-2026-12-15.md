# VTX-300 — contrato de carga e evidência da fila pendente (lote 42)

Data: 15/12/2026  
Base exata: `1ee718b0b05f585696e983afbe9124b8d9cff604` (main após merge do PR #425, lote 41).

## Escopo

Incremento contratual de curadoria do catálogo coringa, complementar aos lotes 39–41. O lote 42 amplia a verificação da fila de 104 registros com `curadoria: pendente`: além da presença no catálogo e da classificação já coberta por contratos anteriores, exige que cada registro pendente mantenha evidência, referências locais existentes e metadados explícitos de uso/carga.

A verificação não reaudita conteúdo-fonte nem promove registros. Não altera `knowledge/catalogo.yaml`, a matriz do lote 36, documentos-fonte, `knowledge/INDEX.md` ou ROADMAP.

## Verificações automatizadas

Teste dedicado: `tests/test_vtx300_lote42.py`.

Para os 104 registros pendentes, o teste exige:

- correspondência integral e sem lacunas entre a fila do catálogo e a matriz de cobertura;
- campo de evidência não vazio e lista de referências locais não vazia, com todos os destinos existentes;
- objeto `uso` estruturado, classe e carga em domínios controlados;
- carga `sob_demanda` para classes de desenvolvimento e histórico;
- textos não vazios para `criterio`, `quando` e `nao_carregar_por_padrao`;
- ausência de maturidade, proprietário e datas/intervalos de revisão não comprovados em registros ainda pendentes.

O teste complementa a validação existente: o validador preserva compatibilidade de registros antigos sem `uso`; este contrato verifica especificamente a fila atual de pendências, para a qual a classificação de carga já foi introduzida.

## Checklist e limites

- [x] Branch criada diretamente da main informada.
- [x] Teste dedicado para a fila completa de 104 registros.
- [x] Evidência própria com escopo, critérios e limites.
- [x] Incremento disjunto dos PRs abertos de VTX-154 (#423) e VTX-293 (#427).
- [x] Nenhuma alteração em catálogo, matriz, documentos-fonte, INDEX ou ROADMAP.
- [ ] Execução local não realizada via API; aguardar CI integral verde na HEAD exata.
- [ ] Revisão independente na HEAD exata.
- [x] Nenhuma promoção de curadoria, maturidade, proprietário ou revisão; VTX-300 permanece parcial.
- [x] Sem A2, custo, deploy, contas, credenciais, segredos, dados pessoais ou permissões.
- [x] Produtor não mescla.

A presença de metadados de uso/carga e de referências verificáveis não equivale a aceite de conteúdo, maturidade ou prontidão. A promoção continua dependente de evidência conjunta de proprietário documental, aceite de maturidade e revisão datada, sem inferência automática.
