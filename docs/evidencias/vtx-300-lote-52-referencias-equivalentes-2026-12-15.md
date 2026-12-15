# VTX-300 — detectar referências equivalentes para o mesmo arquivo (lote 52)

Data: 15/12/2026
Base exata: `52ce73d78c15baa032e502ab298699f3c01c400e` (main após merge do PR #448).

## Escopo

Incremento disjunto dos lotes 44–51. O lote 50 detecta repetição textual exata; este incremento cobre aliases diferentes que, após resolução, apontam para o mesmo arquivo dentro do repositório. Exemplos: segmentos `..` que normalizam para o mesmo destino e links simbólicos internos. O validador mantém a primeira referência válida e registra as ocorrências seguintes como duplicidade equivalente, sem reclassificar o destino como quebrado.

## Arquivos

- `scripts/validar_catalogo.py`: mantém um índice local de destinos resolvidos por registro, somente após validar confinamento e existência do arquivo.
- `tests/test_vtx300_lote52.py`: casos sintéticos para normalização de caminho e alias por link simbólico interno.
- Esta evidência: método, limites e verificações pendentes.

## Verificação

Os testes dedicados verificam uma única ocorrência de duplicidade equivalente, a identificação do primeiro caminho e do alias posterior, e ausência de falso diagnóstico de referência quebrada. O caso de link simbólico é marcado como skipped somente quando a plataforma não oferece suporte à criação do link.

Execução local não realizada nesta sessão: as alterações foram preparadas pela API do GitHub, sem checkout local do repositório. Exigir execução do conjunto unittest e dos gates do CI na HEAD final exata antes de considerar o incremento validado.

## Limites

- Não altera `knowledge/catalogo.yaml`, matriz de cobertura, documentos-fonte, INDEX, ROADMAP ou backlog.
- Não altera a regra de confinamento; referências externas continuam rejeitadas pelo diagnóstico existente.
- Não consulta nem modifica conteúdo real do catálogo ou documentos de clientes; os testes usam diretórios temporários.
- Sem A2, custo, deploy, contas, credenciais, segredos, dados pessoais, permissões ou publicação operacional.
- VTX-300 permanece parcial; este lote não declara curadoria, auditoria ou aceite concluídos.
- Produtor não mescla e não habilita auto-merge.

## Checklist

- [x] Branch criada da main exata.
- [x] Incremento disjunto dos lotes 44–51.
- [x] Implementação, testes sintéticos e evidência registrados.
- [ ] Testes locais executados.
- [ ] CI integral verde na HEAD final exata.
- [ ] Revisão independente na HEAD final exata.
- [x] Produtor não mescla.
