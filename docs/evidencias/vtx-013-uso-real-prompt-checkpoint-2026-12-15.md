# VTX-013 — evidência de uso real de prompt, contexto e memória

Data: 2026-12-15
Instantâneo da evidência: main `7b304a46bdaaa893a2d06a6bea083981aec5cea8` (84 tarefas pendentes no ROADMAP gerado); branch criada sobre a main vigente `57e68da48de44e6dfb84ce71f5bf3df094eee24f` (pós-#501/VTX-291).

## Aceite residual

O documento operacional `knowledge/processos/operacao-de-agentes.md` entrou na main pelo PR #218 (merge `646cf7cf3216a8fff5128007904afb8fae1e8fa7`, 2026-12-14), com CI e revisão independente no merge e entrada no `knowledge/INDEX.md`. A nota da VTX-013 no mestre deixou um único resíduo nomeado: evidência de uso real do prompt/checkpoint. Este registro fecha esse resíduo com a operação real de 2026-12-15, sem alterar o aceite.

## Uso real observado (instantâneo da main base)

Contagens derivadas do diário `backlog/2026-12-15.yaml` na main base, conferíveis por `tests/test_operacao_agentes.py`:

- 34 entradas no diário do dia, 34 IDs únicos, nenhuma duplicada: 24 `concluído`, 9 `em andamento` e 1 `aguardando` — estado do trabalho em artefato versionado (§4), uma entrada por tarefa.
- Nas notas do dia, 30 citam evidência, 25 citam CI, 20 citam HEAD, 15 citam veredito e 24 registram que o produtor não mescla o próprio PR — o critério de pronto checável e a evidência final do modelo de prompt (§3) aparecem no registro, não só na conversa.
- 6 entradas citam a HEAD exata, como pede o checkpoint mínimo (§9): VTX-148, VTX-154, VTX-259, VTX-295, VTX-300 e VTX-301.

## Mapeamento documento → operação

| Regra do documento | Uso real em 2026-12-15 |
|---|---|
| Prompt autocontido (§3): papel, objetivo, entrada, saída, restrições, pronto quando, base/HEAD, escopo, exclusões, escalar se, evidência final | Os despachos do dia foram de uma tarefa inteira por sessão, com aceite completo e exclusões explícitas (frentes e PRs abertos nomeados para não duplicar); o diário registra o resultado com evidência, CI e HEAD. |
| Camadas de contexto (§2): camada 1 curta, material atrás de ponteiros | O `AGENTS.md` da raiz é a camada sempre carregada e aponta para SOP, governança, cartão de partida e INDEX; o detalhe fica sob demanda. |
| Memória em artefato (§4): estado no diário, decisões nas notas, conhecimento em `knowledge/` | O dia fechou 24 tarefas com status e notas no diário; parciais seguiram `em andamento` com pendência nomeada (ex.: VTX-154 aguardando o nome do projeto Supabase Free, sem chaves no chat). |
| Checkpoint e handoff (§5 e §9): retomar sem o histórico do chat | A VTX-272 demonstrou retomada real entre agentes: checkpoint ativo da revisão do PR 488 foi retomado por agente independente só pelo caminho do arquivo, executando o próximo passo e conferindo HEAD e CI (`docs/evidencias/vtx-272-checkpoint-operacional-2026-12-15.md`). |
| Segurança do contexto (§10): hierarquia de instruções, conteúdo não confiável como dado, menor privilégio, sem persistir segredo/PII | Nenhuma entrada do dia registra segredo, credencial ou dado pessoal; pendências que dependem de conta do Samuel foram nomeadas sem pedir chaves no chat, e decisões A2 seguiram com o Samuel em vez de serem executadas pelo agente. |
| Prova antes de conclusão (§10.5) e checklist (§8) | Tarefa só virou `concluído` no diário com evidência citada; o que não fechou ficou parcial nomeado, sem inflar o fechamento. |

## Limites desta evidência

- A evidência cobre a operação do núcleo VTX em 2026-12-15. Ela não mede chamadas de ferramenta nem tokens (isso é a VTX-186) e não substitui o piloto real de editor da VTX-279.
- As contagens são um instantâneo datado da main base; o diário continua crescendo depois dele, e os testes conferem o piso do instantâneo, não igualdade.
- Nenhum custo, conta nova, segredo, dado pessoal, publicação ou decisão A2 foi exercido neste fechamento.

## Verificação

- `tests/test_operacao_agentes.py` ganha testes de consistência desta evidência: instantâneo citado, piso de entradas/conclusões do diário sem ID duplicado, retomada da VTX-272 citada e VTX-013 `concluído` no mestre.
- VTX-013 registrada como `concluído` no mestre e no diário `backlog/2026-12-15.yaml` (uma entrada). O ROADMAP não é editado à mão: o revisor o regenera somente pelo gerador oficial `scripts/gerar_roadmap.py` no mesmo diff (esperado 83 → 82 pendentes na base pós-#501, VTX-013 fora; se a main avançar, a contagem vigente prevalece), sincroniza se a main avançar, aguarda CI verde na HEAD final exata, dá o veredito e mescla. O produtor não mescla o próprio PR.
