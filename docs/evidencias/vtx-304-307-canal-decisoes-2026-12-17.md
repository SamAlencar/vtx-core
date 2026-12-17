# VTX-304/VTX-307 — canal de decisões: schema, validador e protocolo

Data: 2026-12-17. Decisão: A2-2026-012 (Samuel aprovou o registro
estruturado com PR em 2026-12-17 07:27 America/Sao_Paulo).

Entregue neste pacote, sem depender do token nem do desenho final:

- `scripts/validar_decisoes_canal.py`: validador fail-closed de pedidos
  (`backlog/decisoes/pedidos/`) e registros (`backlog/decisoes/registros/`),
  com hash canônico do contexto.
- `tests/test_canal_decisoes.py`: 8 testes, incluindo negativos de opção
  inválida, decisão expirada, hash divergente, e-mail não autorizado,
  pedido inexistente e chave desconhecida.
- `knowledge/processos/canal-decisoes.md`: contrato e protocolo do
  watchdog/agentes (VTX-307).

Declaração de reuso: reaproveitados o padrão de validador offline da
VTX-088 (`scripts/validar_aprovacoes.py`), o registro central de decisões
da VTX-257 e a governança A0–A3 existente; nada duplicado.

Pendente nas tarefas irmãs: função de servidor e token dedicado de Samuel
(VTX-305), cartão na plataforma seguindo a concepção (VTX-306) e ensaio
ponta a ponta com runbook de rotação (VTX-308).
