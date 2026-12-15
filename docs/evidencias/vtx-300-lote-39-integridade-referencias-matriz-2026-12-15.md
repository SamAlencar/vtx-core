# VTX-300 — integridade referencial da matriz de cobertura (lote 39)

Data: 15/12/2026  
Base: `4535738bb69e2b2f0ce9fc707827c8407e691037` (main após o PR #415).

## Escopo

Incremento contratual e disjunto: tornar reproduzível na CI a integridade dos caminhos e das referências documentais da matriz de cobertura criada no lote 36. O lote 38 já verifica igualdade entre os 104 registros pendentes e a matriz; este lote complementa aquela igualdade verificando se os documentos e relatórios apontados continuam presentes no repositório.

## Verificações automatizadas adicionadas

- Esquema CSV exato: `caminho`, `classe`, `status`, `referencia` e `justificativa`.
- Quantidade de 104 linhas, domínios controlados de classe/status e justificativas não vazias.
- Caminhos relativos, sem caminho absoluto ou segmento de travessia `..`.
- Unicidade dos 104 documentos de origem e existência de cada arquivo.
- 12 referências documentais distintas, restritas a `docs/evidencias/*.md`, com existência verificada.

## Checklist e limites

- [x] Base identificada pela SHA completa da main.
- [x] Teste contratual dedicado criado em `tests/test_vtx300_lote39.py`.
- [x] Teste não acessa rede, credenciais, contas ou serviços externos.
- [x] Nenhuma auditoria individual repetida e nenhuma classificação alterada.
- [x] Catálogo, matriz e ROADMAP preservados; gerador oficial não invocado porque não houve mudança de status/backlog executável.
- [x] Exclusões F13/IFC, pilotos e F11 preservadas; VTX-010 fora do escopo.
- [ ] CI integral verde e revisão independente na HEAD exata — aguardados após abertura do PR.

A verificação é estrutural: existência de um arquivo referenciado não certifica seu conteúdo, atualidade ou maturidade. Nenhum registro é promovido; VTX-300 permanece parcial.

Sem A2, custo, contas, credenciais, segredos, dados pessoais, permissões, deploy ou publicação. Produtor não mescla.
