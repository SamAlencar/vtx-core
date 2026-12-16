# Contexto ativo

## Controle de validade

- Responsável: <papel responsável>
- Revisado em: AAAA-MM-DD
- Validade (dias): 180

Checkpoint de handoff entre sessões/agentes. Não dependa da conversa anterior: quem retoma deve conseguir agir lendo este arquivo e conferindo as evidências apontadas. Nunca inclua segredos, tokens ou dados pessoais.

- Estado: inativo
- Incremento / tarefa: `<id ou nome>`
- Objetivo atual: `<uma frase>`
- Feito com evidência: `<resultado + caminho, commit ou PR verificável>`
- Próximo passo exato: `<ação concreta, arquivo/alvo e critério de saída>`
- Não repetir: `<tentativas já feitas e motivo para não repeti-las>`
- Bloqueios: `<nenhum | descrição + quem desbloqueia>`
- Atualizado em: AAAA-MM-DD

Ao pausar com trabalho aberto, mude Estado para `ativo` e preencha todos os campos sem placeholders. Ao concluir, mude para `inativo`, remova detalhes operacionais encerrados e mantenha apenas decisões duradouras em `decisions.md` ou observações tipadas. Valide um checkpoint ativo com `python scripts/validar_memoria.py --checkpoint docs/memoria/contexto-ativo.md`.
