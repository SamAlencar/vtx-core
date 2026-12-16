# Evidência de entregável — VTX-117

- Repositório do artefato: [SamAlencar/vtx-acompanhamento](https://github.com/SamAlencar/vtx-acompanhamento), diretório `painel/`.
- PRs integrados: [#4 — painéis Markdown de portfólio e conexões](https://github.com/SamAlencar/vtx-acompanhamento/pull/4) (merge `219f5f74e08d5b74a9266df152d24b9f1f3addc1`, 2026-12-15) e [#5 — metadados temporais e alertas](https://github.com/SamAlencar/vtx-acompanhamento/pull/5) (merge `a3af12f8e8501236ad51c358f3d3b1eab4d00e5d`, 2026-12-15).
- Pacote complementar: [PR #7 — alerta de conexão quebrada e evidência](https://github.com/SamAlencar/vtx-acompanhamento/pull/7), com `painel/EVIDENCIA-VTX-117.md` naquele repositório.

O entregável aceito é o painel Markdown de conexões por projeto (`gerador/painel.py` gera `conexoes.md` dos dois manifestos VTX-115, somente leitura, fora da árvore Git, modo 0600, sem `segredo_ref`), com os três alertas do aceite: conexão quebrada (`resultado: falha` declarado pela origem da observação), sem verificação há mais de 48 h e expirando em 30 dias. Validado em 2026-12-16 com os manifestos reais (2 manifestos, 0 conexões declaradas, nenhum alerta calculado) e 21 testes sintéticos verdes. Nenhum relatório real é versionado ou publicado; status, timestamp, expiração e resultado são declarados e não provam conectividade ou saúde.
