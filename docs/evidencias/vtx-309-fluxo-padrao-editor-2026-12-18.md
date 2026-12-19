# VTX-309 — fluxo padrão no editor (parcial nomeada)

Decisão de Samuel em 2026-12-18: fluxo padrão é ele direto com agente no
Cursor/VS Code, pedido curto, sem prompt detalhado e sem intermediário; e
ele é avisado da necessidade de aprovação, com tudo preparado e pedido
registrado. Despacho autorizado por ele no mesmo dia.

## Entregue neste pacote

- `knowledge/processos/fluxo-padrao-editor.md`: roteador de intenção
  (aprovar desenho, executar tarefa, revisar PR, começar projeto, corrigir
  algo, fila de aprovações), aviso de aprovação pelo canal de decisões
  (A2-2026-012; até a plataforma estar pronta, aviso no chat com a fila
  inteira quando ele pedir, sem cobrar adiado), protocolo de sessão e
  protocolo de encerramento com registro completo sozinho.
- Entrada do core: seção no `AGENTS.md` e espelhos
  `.github/copilot-instructions.md` e `.cursor/rules/fluxo-padrao-editor.mdc`.
- Template de projeto: mesma entrada em `templates/projeto/AGENTS.md`,
  Copilot e regra Cursor, esta última na lista GERIDOS de
  `scripts/sincronizar_regras.py` e no inventário, para projeto nascer com
  entrada e a sincronização mantê-la.
- Entrada própria no `vtx-acompanhamento` em PR daquele repositório, com as
  ressalvas do projeto.
- Paridade testada em `tests/test_fluxo_padrao_editor.py`.

## Pendente nomeado

Prova real: sessão de Samuel no editor com pedido curto, relatando o que o
agente carregou e fez sem prompt detalhado (VTX-279/VTX-062). Dono: Samuel.
Até lá a VTX-309 segue parcial nomeada, não concluída.

## Declaração de reuso

Reaproveitados: canal de decisões A2-2026-012 e
`knowledge/processos/canal-decisoes.md`; cartão de partida; mecanismo
GERIDOS/inventário de templates; formato de teste de paridade de
`tests/test_agents_md.py`. Lacuna: nenhum roteador de intenção existia na
entrada — criado neste pacote. Sem custo, MCP, credencial ou publicação
novos.
