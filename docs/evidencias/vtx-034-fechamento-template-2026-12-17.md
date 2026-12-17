# Evidência — VTX-034 fechamento do template de história de usuário (2026-12-17)

## Reverificação

Sobre a main `f690712d7e591c5b9b6ada1cfef0cf20877ed2da`, pela API do
helper: mestre `backlog/projeto.yaml` com a VTX-034 em `a fazer`
(defasado), entregável `knowledge/templates/historia-de-usuario.md`
presente, diário de 2026-12-07 com uma entrada `concluído`, diário de
2026-12-17 sem entrada da tarefa, ROADMAP de pendentes sem a VTX-034
(status efetivo já `concluído`) e nenhuma menção à tarefa em
`backlog/decisoes.yaml`. O PR #69 foi reverificado como mesclado
(`merged=true`, merge `1a3ffd2a`, HEAD final `1e2f5c99`).

O template já cobria formato da história, cartão/conversa/confirmação,
fonte obrigatória, Gherkin em português, INVEST/Definition of Ready,
Definition of Done, bloco copiável com campos, fatiamento vertical e
fontes conferidas. As lacunas reais para uso por agentes eram duas:

- sem anti-padrões explícitos, o agente não tinha sinal/correção para
  tarefa técnica disfarçada, solução embutida, critério com adjetivo,
  cenário incompleto, épico disfarçado, dependência escondida, dado
  real no exemplo ou fonte ausente;
- o único exemplo era a HU-04 real do med-hub, com lacunas apontadas
  de propósito (cenários sem `Dado`/`Quando`): faltava um exemplo
  sintético completo e preenchido para copiar o formato sem suposição.

## Entrega

- `knowledge/templates/historia-de-usuario.md`: regra de cenário
  completo e verificável (`Dado`/`Quando`/`Então` em ordem, recusa com
  motivo, limite/fronteira), seção **Exemplo sintético** (HU-S1
  fictícia, campos preenchidos, quatro cenários completos incluindo
  esquema de fronteira, sem placeholder nem adjetivo vago) e seção
  **Anti-padrões** (dez sinais com correção).
- `tests/test_historia_de_usuario.py`: contrato reforçado — exemplo
  sintético sem placeholder, ordem `Dado`/`Quando`/`Então` em cada
  cenário, `Mas` nas recusas, ausência de adjetivo vago, tabela de
  anti-padrões e reconciliação mestre/diários/ROADMAP.
- Mestre reconciliado de `a fazer` para `concluído`, com nota sem
  apagar histórico; diário de 2026-12-17 com uma entrada `concluído`.
- Frequência de acesso do produtor registrada (206 registros, ids
  únicos), com as duas lacunas declaradas.
- ROADMAP somente pelo gerador oficial: sem diff esperado, porque o
  status efetivo, o título e o entregável não mudam; paridade conferida
  no gate de qualidade do CI. O gerador não foi executado localmente
  (sem checkout completo nesta rota), declarado.

## Declaração de reuso

Reusados sem duplicar: o template e o teste já na main (PR #69), o
exemplo real HU-04 do PRD do med-hub mantido como está, o padrão de
reconciliação formal das VTX-031/VTX-253/VTX-255 (diário concluído com
mestre defasado), o formato de evidência e de frequência das entregas
de 2026-12-17 e as fontes já conferidas do próprio template. Nenhum
documento de conhecimento novo foi criado; o INDEX já lista o template
na linha 68 e não mudou.

## Limites

Fechamento sujeito a CI verde e veredito independente na HEAD final
exata; produtor não revisa nem mescla o próprio PR. Ruff indisponível
localmente e suíte completa só no CI, declarados; localmente rodaram o
teste da tarefa e as validações de YAML/JSONL descritas no PR. Sem A2
executada, custo, publicação, segredo, dado real ou pessoal ou mudança
administrativa; o exemplo novo é só sintético.

## Correção do revisor independente

Sincronização em união sem reversão sobre a main do merge do PR #706
(VTX-076; preserva também VTX-083 do PR #705): mestre, diário e
frequência em união, demais arquivos da main restaurados na árvore.
Sondagem só com sintético reproduziu variantes do mesmo mecanismo que
o contrato ainda aceitava: placeholder com espaço, `{{...}}`,
`[preencher]`, `TODO`/`TBD`/`XXX`; adjetivo vago sinônimo (eficiente,
simples, amigável e afins); ordem Dado/Quando/Então falsificada pelo
título do cenário; status citado em nota ou entrada duplicada no
mestre; VTX-034 no ROADMAP sem negrito. Fechadas no mesmo teste
(passos ancorados no início da linha, status ancorado, unicidade no
mestre, dez anti-padrões nomeados), sem sobrebloquear o exemplo
vigente. Frequência do revisor registrada na união.
