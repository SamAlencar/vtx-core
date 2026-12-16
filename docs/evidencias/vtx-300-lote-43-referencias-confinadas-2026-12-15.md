# VTX-300 — referências locais confinadas ao repositório (lote 43)

Data: 15/12/2026  
Base exata: `946bfa7eec402a96bf26ffcae63c215dd440b2bb` (main após merge do lote 42).

## Escopo

Incremento contratual de curadoria do catálogo coringa. O lote 43 acrescenta uma verificação específica de confinamento das referências dos 104 registros ainda marcados como `curadoria: pendente`.

O teste não altera catálogo, matriz, documentos-fonte, índice, validador ou ROADMAP. Não promove curadoria, maturidade, proprietário ou datas de revisão.

## Verificação automatizada

Teste dedicado: `tests/test_vtx300_lote43.py`.

Para cada referência dos registros pendentes, exige:
- lista presente e não vazia, sem referências duplicadas;
- caminho relativo em formato POSIX normalizado;
- rejeição explícita de prefixos de unidade Windows (`C:/...`, inclusive formas relativas `C:...`) e caminhos UNC;
- ausência de caminho absoluto e de segmentos de travessia (`..`);
- resolução final dentro da raiz do repositório, inclusive após resolução de links simbólicos;
- destino existente e correspondente a arquivo regular.

O teste sintético cobre prefixos `C:`, caminhos UNC com barras e barras invertidas e um caminho POSIX relativo válido. A verificação complementa o teste do lote 42: existência isolada de um destino não basta se o caminho puder escapar da raiz do repositório.

## Checklist e limites

- [x] Branch criada diretamente da main informada.
- [x] Teste dedicado para a fila pendente completa.
- [x] Testes sintéticos para unidade Windows e UNC.
- [x] Evidência própria atualizada com critérios e limites.
- [x] Apenas dois arquivos do lote; sem sobreposição de caminhos com os PRs abertos.
- [x] Sem alteração de catálogo, matriz, documentos-fonte, INDEX ou ROADMAP.
- [ ] CI integral verde na HEAD exata.
- [ ] Revisão independente na HEAD exata.
- [x] VTX-300 permanece parcial; nenhuma promoção de curadoria.
- [x] Sem A2, custo, deploy, contas, credenciais, segredos, dados pessoais ou permissões.
- [x] Produtor não mescla.

O teste valida apenas a integridade estrutural dos caminhos referenciados no checkout. Não atesta correção, qualidade, atualidade, licença ou prontidão do conteúdo referenciado.
