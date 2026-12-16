# VTX-291 — dado pessoal e LGPD por projeto

Data: 2026-12-15
Base do produtor: `73c8e6dbe89e1d148954131591dfeebbfd01fb2d` (main vigente no despacho).

## Aceite e evidência

Aceite do mestre (`backlog/projeto.yaml`, VTX-291): "Finalidade, base legal, retenção e acesso por projeto de cliente, com checklist de entrega."

Estado encontrado na base: o guia `knowledge/seguranca/lgpd-por-projeto.md` já existia (incremento anterior registrado no catálogo, PR #148 na origem) com registro preenchível, matriz de acesso, retenção/eliminação, fornecedores/transferências, direitos, incidentes e checklist, mas a VTX-291 seguia `a fazer` e o registro era só prosa/tabela: nada impedia entregar um registro com finalidade genérica, base legal incompatível com a classe do dado, retenção indefinida, acesso genérico ou checklist pendente. Este pacote fecha essa lacuna sem reescrever o guia.

- **Finalidade, base legal, retenção e acesso por projeto:** guia §3 (registro obrigatório, uma linha por categoria/finalidade), §4 (base legal por finalidade, papéis), §5 (acesso por função/ambiente, menor privilégio, isolamento) e §6 (retenção por categoria/finalidade, eliminação e backup), agora com a forma estruturada da §3.2.
- **Registro verificável:** `scripts/validar_registro_lgpd.py`, fail-closed. Reprova placeholder, finalidade genérica, artigo incompatível com a classe (comum art. 7º, sensível art. 11, criança/adolescente art. 14), legítimo interesse sem balanceamento, consentimento sem revogação, retenção indefinida ou sem prazo/evento, função genérica inclusive em texto livre, qualquer operação em produção por desenvolvimento/QA/agente de IA (também em texto livre, como “agente de IA” ou “desenvolvedor”, e não só consulta/exportação) sem exceção com justificativa, escopo, janela, responsável, trilha de auditoria e aprovação, placeholder em formato `<...>`/TODO, CPF sem pontuação, retenção de prazo zero, artigo não inteiro, finalidade genérica embutida em texto maior e item central do checklist marcado `nao_aplicavel`, sistema fora do Brasil sem mecanismo de transferência, checklist pendente/ausente e dado pessoal real (padrão de CPF ou e-mail) no próprio registro.
- **Exemplo sintético completo:** `docs/evidencias/vtx-291-registro-sintetico.yaml` — projeto, cliente, controlador, operador e decisões fictícios, só categorias, nenhum dado pessoal real; três linhas (cadastro comum, registros de acesso com guarda de 6 meses, preferência de acessibilidade sensível com consentimento específico e revogação), cada uma com finalidade, necessidade, base legal com artigo, operadores, sistemas/país, acesso por função/ambiente, retenção com prazo ou evento, eliminação com ciclo de backup e evidência; direitos do titular, incidente e checklist de entrega com 11 itens sem pendência.
- **Checklist de entrega:** guia §9–§10 e item obrigatório do registro estruturado; item `pendente` ou ausente bloqueia a entrega no validador, `nao_aplicavel` exige justificativa e `concluido` exige evidência.

## Verificação executada

- `python scripts/validar_registro_lgpd.py docs/evidencias/vtx-291-registro-sintetico.yaml` → "Registro LGPD valido: 3 linha(s) categoria/finalidade, checklist de entrega com 11 itens sem pendencia."
- `python -m unittest tests.test_registro_lgpd tests.test_lgpd_por_projeto tests.test_lgpd_compliance` → testes OK, incluindo controles negativos de cada regra acima, os contornos de texto livre/checklist encontrados na revisão independente e a CLI (aceita o exemplo, reprova arquivo inexistente).

## Limites nomeados

- O validador confere completude e coerência interna; não escolhe base legal, não certifica conformidade e não substitui a decisão do controlador, assessoria jurídica nem a aprovação A2 de Samuel. As bases legais do exemplo são a decisão simulada do controlador fictício, não recomendação para projeto real.
- Nenhum dado pessoal real foi coletado, acessado ou registrado; nenhum projeto de cliente real foi preenchido neste pacote. O registro real de cada cliente nasce no repositório daquele cliente, com decisão do controlador e A2.
- Adoção do modelo nos esqueletos de template não foi tocada: é área da VTX-266 (catálogo/templates), em andamento em outra frente.
- Curadoria do documento no catálogo permanece pendente, sem inferir proprietário ou data de revisão.
- O registro estruturado declara uma classe por linha; categoria que pertença a mais de uma classe (seção 2 do guia) deve ser separada em linhas ou confirmada na classe de maior proteção antes do uso, pois o validador não combina classes.
