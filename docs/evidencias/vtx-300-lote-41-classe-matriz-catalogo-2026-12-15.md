# VTX-300 — correspondência de classe entre matriz e catálogo (lote 41)

Data: 15/12/2026  
Base: `f5ace6b33d263ed8617edb36a612a941d12a7ea8` (merge do PR #421, lote 40).

## Escopo

Incremento contratual independente dos lotes anteriores: verificar que a classificação de navegação registrada na matriz de cobertura do lote 36 permanece coerente com o campo `uso.classe` do registro correspondente em `knowledge/catalogo.yaml`.

A matriz possui 104 registros pendentes. O lote 39 verificou estrutura, domínios, unicidade e existência dos caminhos/referências; o lote 38 verificou a cobertura do conjunto pendente. Este lote acrescenta a reconciliação semântica entre as duas fontes para a dimensão `classe`, sem repetir auditoria de conteúdo.

## Verificação automatizada

Teste dedicado: `tests/test_vtx300_lote41.py`.

- Exige 104 linhas e caminhos sem duplicidade.
- Para cada linha, exige caminho presente no catálogo.
- Restringe a classe aos valores `operacional`, `desenvolvimento` e `historico`.
- Exige `uso` estruturado no registro e igualdade exata entre `matriz.classe` e `catalogo.uso.classe`.
- Não altera a matriz, o catálogo, documentos-fonte ou metadados.

## Checklist e limites

- [x] Branch criada diretamente da base exata informada.
- [x] Teste contratual dedicado e evidência próprios adicionados.
- [x] Incremento limitado à correspondência da classe; sem auditoria individual repetida.
- [x] Sem alteração de catálogo, matriz, documentos-fonte ou ROADMAP.
- [ ] Execução local não realizada via API; aguardar CI integral verde na HEAD exata.
- [ ] Revisão independente na HEAD exata.
- [x] VTX-300 permanece parcial; nenhum registro promovido ou tarefa encerrada.
- [x] Sem A2, custo, deploy, contas, credenciais, segredos, dados pessoais ou permissões.
- [x] Produtor não mescla.

A igualdade estrutural de classes não certifica conteúdo, qualidade, maturidade ou prontidão dos documentos. Divergências, se encontradas pela CI, devem ser tratadas com evidência própria, não corrigidas por inferência neste lote.
