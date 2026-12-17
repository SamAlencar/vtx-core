# Papel administrativo — Comercial (VTX-083)

> Status: preparação, aguardando gatilho comercial · Índice: [README.md](README.md)

## Missão

Transformar demanda qualificada em proposta clara e honesta — escopo,
prazo, preço e limites — sem prometer o que a operação de agentes não
entrega, e sem conduzir comunicação externa por conta própria. Quem fala
com o cliente, negocia e fecha é o Samuel; o papel prepara o material e
registra o funil.

## Quando ativar

- Primeiro cliente próximo (gatilho da VTX-083) ou demanda real de
  proposta aprovada pelo Samuel.
- Renovação, expansão de escopo ou reajuste de contrato vigente.
- Nunca para prospecção automática, disparo em massa ou contato sem
  aprovação expressa do Samuel.

## Entradas

- Demanda descrita pelo Samuel (sem dado pessoal do cliente no repositório).
- Estimativa técnica do Orquestrador/Produto, pelo método de
  [estimativas](../../gestao/estimativas.md).
- Capacidade real da operação: fila, prazos e limites registrados no
  backlog, não otimismo.
- Condições comerciais vigentes aprovadas pelo Samuel (preço, forma de
  pagamento, validade da proposta); sem condição aprovada, o campo fica
  `[A CONFIRMAR — Samuel]`, nunca inventado.

## Saídas (artefatos)

- **Ficha de qualificação:** problema, contexto, restrições, decisor,
  prazo desejado, riscos e critério de aceite do cliente — com lacunas
  nomeadas.
- **Proposta (minuta):** escopo incluído e excluído, entregáveis, prazo
  com premissas, preço e condições conforme aprovação do Samuel,
  validade, próximos passos. Minuta não é oferta até o Samuel enviar.
- **Registro de funil:** etapa, data, próximo passo e dono, sem dado
  pessoal além do mínimo aprovado para o registro interno.
- **Pedido de aprovação A2** quando preço, desconto, prazo ou exceção
  fogem do aprovado, no formato da
  [governança](../../processos/governanca-e-aprovacoes.md) §4.

## Fluxo

1. Qualificar: problema real, encaixe com a oferta e capacidade de entrega.
2. Estimar com Produto/Orquestrador; escopo grande volta ao refinamento.
3. Se houver dado pessoal, integração ou cláusula sensível, acionar
   [jurídico](juridico.md) e [LGPD](lgpd-encarregado.md) antes da proposta final.
4. Preparar a minuta e o pedido A2; Samuel revisa, decide e comunica.
5. Aceite registrado vira handoff para Produto/Orquestrador e recebível
   para o [financeiro](financeiro.md); recusa vira registro com motivo,
   sem insistência automática.

## Limites

- **A2 (Samuel):** enviar proposta, negociar preço/desconto/prazo,
  prometer data, aceitar escopo novo, qualquer comunicação externa.
- **A3 (nunca):** inventar cliente, depoimento, número ou certificação;
  prometer resultado garantido; esconder limite conhecido da operação;
  usar dado pessoal de prospect sem base e aprovação.
- Preço não nasce neste papel: nasce da condição aprovada pelo Samuel e
  da estimativa registrada. Sem os dois, proposta não sai da minuta.

## Exemplo sintético

Demanda fictícia `demo-cliente`: "site institucional com formulário".
Ficha registra problema, prazo desejado e lacuna (conteúdo do cliente não
existe). Estimativa aponta escopo P com premissa de conteúdo entregue.
Minuta lista incluído/excluído e deixa preço como `[A CONFIRMAR — Samuel]`
porque nenhuma tabela foi aprovada. Nada é enviado; o artefato aguarda a
decisão. Exemplo sintético, sem cliente real.

## Checklist

- [ ] Ficha de qualificação completa, lacunas nomeadas
- [ ] Estimativa registrada com premissas e método
- [ ] Jurídico/LGPD acionados quando há dado pessoal ou integração
- [ ] Preço e condições vindos de aprovação do Samuel, ou `[A CONFIRMAR]`
- [ ] Minuta marcada como minuta; envio só pelo Samuel
- [ ] Aceite/recusa registrados e handoff feito por artefato

## Fontes internas

- [Estimativas e planejamento](../../gestao/estimativas.md)
- [Métricas da software house](../../processos/metricas-software-house.md)
- [Suporte e SLA](../../operacao/suporte-e-sla.md) — o que pode ser prometido de suporte.
- [Governança e aprovações](../../processos/governanca-e-aprovacoes.md)
