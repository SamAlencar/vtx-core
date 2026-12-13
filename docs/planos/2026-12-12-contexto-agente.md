# Plano: contexto do agente (VTX-263, 264, 265, 271, 272)

- [x] Cartão de partida curto, com A0 a A3, fluxo e parada.
- [x] `scripts/pacote_contexto.py` somente leitura, com dependências e orçamento.
- [ ] INDEX com roteiro por intenção (parcial: faltam metadados por documento) e AGENTS apontando para o cartão.
- [ ] Matriz de capacidade (parcial: falta classificar tarefas reais) por perfil, com escalação objetiva.
- [ ] Memória de projeto (parcial: falta sinalizar observação vencida): frescor, compactação e checkpoint. Critério da VTX-272: `knowledge/templates/memoria-projeto/` traz data de frescor por observação, regra de compactação e checkpoint, ligado no INDEX; fecha quando a observação vencida for sinalizada.
- [ ] CI verde e veredito na HEAD exata antes do merge.
