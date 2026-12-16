# Plano — VTX-253 fechamento do contrato de handoff

## Objetivo
Fechar as ressalvas registradas na revisão do PR #271 sem redefinir o schema estrutural nem os limites das VTX-177, VTX-294 e VTX-296.

## Alterações
- Tratar arquivo de handoff ausente/ilegível com erro limpo e falha fechada.
- Avaliar os cinco prompts da VTX-239; documentar quando há transferência real e exigir schema/validador nesses fluxos.
- Cobrir os cinco prompts e o arquivo ausente com testes de regressão.
- Registrar evidência e estado efetivo no diário; a revisão independente fecha a tarefa neste mesmo PR (diário `concluído` e ROADMAP somente pelo gerador oficial), com merge apenas após CI verde e veredito na HEAD final exata.

## Limites
Sem A2, mudança de permissão, serviço externo, credencial, dado pessoal, custo, deploy ou publicação. Produtor não mescla.
