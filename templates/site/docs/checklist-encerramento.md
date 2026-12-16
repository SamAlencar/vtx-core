# Checklist de encerramento (offboarding)

Usar ao encerrar a relação com o cliente, transferir a operação para outra
equipe ou arquivar o projeto. Marcar cada item com responsável e data;
item que não se aplica recebe `N/A` com justificativa objetiva, nunca fica
em branco. Nunca registrar aqui credencial, token, segredo ou dado pessoal:
registrar apenas que a ação foi feita, por quem e quando.

| Campo | Valor |
|---|---|
| Projeto | _preencher_ |
| Responsável pelo encerramento | _preencher: papel_ |
| Data combinada de encerramento | _preencher_ |
| Destino do código e dos dados | _preencher: cliente, nova equipe ou arquivo_ |

## 1. Preparação e comunicação

- [ ] Encerramento, prazos e destino combinados e registrados por escrito
- [ ] Inventário de acessos, dados, código, domínios e serviços de terceiros
  levantado antes de qualquer revogação
- [ ] Pendências abertas listadas com dono e prazo, ou encerradas com
  justificativa
- [ ] Janela de transição combinada, com canal de suporte até a data final

## 2. Dados

- [ ] Dados do cliente inventariados: banco, arquivos, anexos e relatórios
- [ ] Exportação entregue em formato aberto ou contratado, sem segredo
  embutido
- [ ] Recebimento e legibilidade da exportação confirmados pelo cliente
- [ ] Backups do cliente entregues ou descartados conforme o contrato
- [ ] Retenção e exclusão de cópias definidas conforme contrato e LGPD;
  exclusão só após a confirmação de recebimento
- [ ] Dado pessoal em logs, tickets e anexos tratado na mesma regra

## 3. Código

- [ ] Repositório transferido ao cliente ou arquivado, com histórico
  preservado
- [ ] Documentação entregue: README, arquitetura, runbook,
  [suporte e manutenção](suporte.md) e decisões registradas
- [ ] Instruções de build, teste e deploy conferidas a partir do
  repositório entregue
- [ ] Dependências e licenças de terceiros listadas, com versões
- [ ] Pipeline de CI entregue funcionando ou com pendência nomeada
- [ ] Credenciais de deploy substituídas pelas do cliente antes da
  transferência ser dada como concluída

## 4. Acessos

Revogar somente depois das seções 2 e 3 confirmadas:

- [ ] Acessos ao repositório e à organização revogados ou transferidos
- [ ] Hospedagem, banco de dados e armazenamento transferidos ou revogados
- [ ] Domínio, DNS e certificados transferidos ao cliente
- [ ] E-mail, canal de suporte e monitor de disponibilidade encerrados ou
  transferidos
- [ ] Serviços de terceiros (pagamento, mensagens, análise, mapas)
  transferidos, encerrados ou com dono nomeado
- [ ] Contas de serviço, sessões, chaves de API e tokens revogados
- [ ] Segredos que a equipe conhecia rotacionados pelo novo dono, sem
  registrar nenhum valor neste checklist
- [ ] Acesso de agentes e automações ao projeto removido

## 5. Validação final

- [ ] Cliente ou nova equipe acessa código, dados e ambientes sem ajuda da
  equipe que sai
- [ ] Equipe que sai não mantém acesso a nenhum ambiente do cliente
- [ ] Custos recorrentes em nome da equipe encerrados ou transferidos,
  sem cobrança nova assumida no encerramento
- [ ] Registro final assinado ou confirmado por escrito, com pendências
  nomeadas, dono e prazo
- [ ] Este checklist preenchido arquivado com o projeto, sem segredo nem
  dado pessoal

<!-- vtx-contract
tipo_projeto: interno
risco: baixo
etapa: planejamento
aplicabilidade: nao_aplicavel
responsavel: "Produto"
evidencia: "Perfil interno e PRD identificam escopo sem cliente nem encerramento contratado."
gate: "Reavaliar acessos, dados e código antes de qualquer encerramento ou transferência a cliente."
justificativa: "O perfil interno não prevê entrega a cliente nem offboarding contratado; reavaliar se o escopo mudar."
-->
