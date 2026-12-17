# VTX-NNN — [título da tarefa]

> Revisão independente obrigatória antes do merge (VTX-172): quem produz
> não revisa nem mescla o próprio PR. O veredito vale só para a HEAD
> exata revisada; push novo exige veredito novo nessa HEAD. Regra geral:
> `knowledge/processos/governanca-e-aprovacoes.md` §10 e
> `knowledge/processos/porta-para-producao.md`.

## Tarefa e aceite

- Tarefa: VTX-NNN (uma tarefa inteira por PR; parcial só com bloqueio
  e dono nomeados abaixo).
- Aceite completo conferido no backlog mestre/diário na `main` atual:
  [resumo do aceite, sem copiar o backlog inteiro].
- Resultado reivindicado: concluída com evidência / parcial nomeada
  (não concluída).

## O que mudou

- [arquivos e comportamento, em linguagem concreta].

## Evidência por critério de aceite

- [ ] Cada critério tem teste, comando, simulação ou checklist
  verificável citado (nunca só afirmação).
- [ ] Testes locais executados antes do push: [comandos e resultado;
  declarar o que não rodou e por quê].
- [ ] `ruff` executado antes do push, ou indisponibilidade declarada
  com o gate `lint-python` do CI como conferência.
- [ ] Evidência versionada em `docs/evidencias/` com declaração de
  reuso (o que foi reaproveitado, sem duplicar fonte).

## Reconciliação e registros

- [ ] Backlog mestre (`backlog/projeto.yaml`) e diário do dia
  (`backlog/AAAA-MM-DD.yaml`, uma entrada) reconciliados.
- [ ] `knowledge/ROADMAP.md` somente pelo gerador
  (`scripts/gerar_roadmap.py`), nunca editado à mão.
- [ ] Registro de frequência de acesso acrescentado em
  `registro/frequencia-acesso/AAAA-MM.jsonl`.
- [ ] Catálogo/INDEX/roteamento atualizados quando o entregável entra
  ou muda na base de conhecimento.

## Limites e bloqueios

- [ ] Sem A2 executado sem decisão do Samuel: custo novo, produção/
  publicação, comunicação externa, dado pessoal, credencial/permissão
  nova, mudança administrativa ou jurídico.
- [ ] Sem segredo, credencial ou dado real/pessoal no diff, no título
  ou nos comentários (dado de teste é sintético e rotulado).
- Bloqueio nomeado (se parcial): [o que falta] — dono: [Samuel /
  tarefa VTX-NNN / ambiente real].

## Para o revisor

- HEAD a revisar: `[sha]` (veredito cita a HEAD exata).
- Classe de risco (porta-para-producao §4): trivial / normal /
  sensível / crítica.
- Etiqueta `precisa do Samuel` aplicada quando a classe exige.
- O revisor pode corrigir o PR em revisão (inclusive CI vermelho),
  registrando a correção, aguardando CI verde na HEAD final exata,
  dando o veredito nessa HEAD e mesclando sem devolver ao produtor —
  sem ampliar escopo nem executar A2.
