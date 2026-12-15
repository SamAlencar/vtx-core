# VTX-289 — evidência e reconciliação do cofre de segredos

Data: 15/12/2026

## Escopo e base

- Repositório: `SamAlencar/vtx-core`.
- Base solicitada e conferida: `d24ae19a62df7d7122d26ad82400cc245e2ddbb3`.
- Tarefa: VTX-289, cofre de segredos para agentes.
- Entregável: `knowledge/seguranca/cofre-de-segredos.md`.
- Decisão preservada: `.env` local fora do Git; GitHub Secrets/Environments para CI/deploy; Bitwarden como cofre; 1Password descartado por custo.

## Reconciliação do que já existia

- `.gitignore` já excluía `.env` e `.env.*`, mantendo apenas `.env.example`.
- `.cursorignore` já excluía os mesmos arquivos do contexto do Cursor.
- `tests/test_segredos.py` já cobria a existência dos documentos do pacote e a menção a Bitwarden/1Password.
- `knowledge/INDEX.md` já indexava o documento como item 89.
- `knowledge/catalogo.yaml` já mantinha o registro do documento, referências e curadoria pendente. A entrega não promove maturidade, proprietário ou revisão sem evidência.
- VTX-062 (ambiente de agentes de nuvem) e VTX-224 (deny rules e segredos fora do contexto) permanecem relações de contexto; não foram alteradas.

## Incremento entregue

O procedimento foi ampliado para especificar papéis e fronteiras entre agente, responsável pelo cofre e executor confiável; menor privilégio por projeto/ambiente; fluxo local; GitHub Actions/Environments; uso administrativo do Bitwarden; proibições de exposição; resposta a suspeita de vazamento; checklist e evidência sanitizada.

A principal ressalva técnica foi explicitada: `.gitignore` e `.cursorignore` não isolam processos. Se agente e executor compartilham usuário/shell irrestrito, não é correto afirmar que o agente usa a chave sem poder lê-la. O fluxo exige executor isolado, allowlist e retorno sanitizado.

## Testes e validações

A suíte em `tests/test_segredos.py` foi ampliada para cobrir:
- decisões de armazenamento e a alternativa descartada;
- separação agente/executor e condição de isolamento;
- controles do workflow e proibições de exposição;
- regras de exclusão do Git e do contexto do Cursor;
- ausência de padrões comuns de credenciais reais no documento.

A suíte integral do repositório e o Ruff devem ser confirmados pelo CI na HEAD do PR. Esta evidência não declara CI verde antes da execução nem substitui o veredito independente.

## Bloqueio nomeado — mantém VTX-289 parcial

**Bloqueio: não há executor isolado nem integração Bitwarden→executor autorizados e comprovados no escopo atual.** Não foi demonstrado que um agente real consiga acionar uma operação com credencial sem ter capacidade de ler o valor. Também não foram inspecionados Secrets/Environments ou permissões efetivas do GitHub.

Não foram criadas contas, credenciais, Secrets, Environments, permissões, integrações ou custos; nenhum valor secreto foi recebido, consultado ou registrado. Nenhum deploy/publicação ou A2 foi realizado. A pendência exige desenho/aprovação específica e evidência operacional autorizada. Até então, VTX-289 permanece `em andamento`; não marcar concluída.

## Reconciliação do backlog e do índice

- O status mestre permanece `a fazer`; o diário mais recente que cita VTX-289 prevalece e permanece `em andamento`.
- A entrada diária de 12/12 será atualizada com o escopo realizado e o bloqueio, sem alterar outras tarefas.
- O documento já consta no `knowledge/INDEX.md` e em `knowledge/catalogo.yaml`; não é necessária duplicação.
- `knowledge/ROADMAP.md` não é editado manualmente. A consistência será conferida pelo gerador oficial `python scripts/gerar_roadmap.py` no pipeline de qualidade.
- VTX-154 e VTX-300 não fazem parte desta entrega e não foram alteradas.
