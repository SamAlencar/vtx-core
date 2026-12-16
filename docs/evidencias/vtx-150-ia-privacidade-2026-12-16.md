# VTX-150 — Privacidade em IA: evidência de fechamento (2026-12-16)

Aceite do mestre: checklist por provedor e regra de minimização, com ZDR dependente de aprovação do provedor e BYOK valendo a conta do projetista. Dependências: VTX-031 (guia LGPD na base, §2.7 apontando para esta tarefa) e VTX-148 (orquestração na base; fechamento formal no PR #517).

## O que foi entregue

- `knowledge/conformidade/ia-privacidade.md`: conceitos (operador, transferência internacional, não treino, ZDR, minimização, BYOK, classes de dado), checklist por provedor × modelo × endpoint com campo, o que conferir e evidência, validade de revisão de 180 dias, regra de minimização em seis passos e decisão de envio.
- `core/privacidade_ia.py`: política pura fail-closed — `pendencias_provedor` (campo ausente, sem não treino, sem ZDR aprovado, retenção diferente de zero, sem DPA, mecanismo de transferência inválido, subprocessadores não listados, exclusão não solicitável, BYOK sem titular, revisão vencida/futura), `minimizar_prompt` (redige CPF, e-mail, telefone e cartão devolvendo só tipo e contagem) e `decidir_envio` (sensível bloqueado, sintético minimizado, pessoal só com checklist vigente e minimizado, classe desconhecida bloqueada).
- `tests/test_privacidade_ia.py`: testes sintéticos da política e do contrato documental (campos do checklist no documento, INDEX e roteamento). Identificadores fictícios montados em tempo de execução; nenhum dado, provedor ou conta real.
- INDEX (item 109) e `roteamento.json` (documento + intenção) no mesmo pacote. Registro no `catalogo.yaml` fica na fila de curadoria da VTX-300 (`sem registro: 2` nomeado nos testes do catálogo, junto da VTX-063).

## Limites nomeados (fora do aceite)

- Nenhum provedor é pré-aprovado: contratar, assinar DPA, pedir ZDR ou aceitar termos é decisão do Samuel (A2), com conta e custo próprios; política de provedor específico só é afirmada após conferência na fonte oficial no ato do registro.
- Ligar o redator no harness de um projeto concreto e registrar um provedor real aprovado são do projeto que for usar dado pessoal; até lá, dado sintético ou provedor já aprovado e registrado.
- ROADMAP somente pelo gerador oficial `scripts/gerar_roadmap.py` no mesmo diff ou, se a paridade falhar, pelo revisor com o gerador — nunca edição manual. Produtor operou só pela API, sem executar código de clone local; testes e ruff pelo CI na HEAD exata.

Sem A2 novo (`A2-2026-002` já registrada), custo, conta, segredo, dado pessoal ou publicação. Produtor não mescla o próprio PR.
