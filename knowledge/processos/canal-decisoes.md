# Canal de decisões por registro estruturado

Decisão de Samuel em 2026-12-17 (A2-2026-012): aprovar decisões dentro da
plataforma de acompanhamento por registro estruturado escrito como PR,
válido somente após CI verde e merge. Comentário em PR e issue foram
recusados como canal: texto livre é frágil para máquina ler, é editável e
o autor no GitHub é a conta compartilhada, sem provar que foi Samuel.
Silêncio nunca aprova.

## Conceitos

- **Pedido** (`backlog/decisoes/pedidos/DEC-AAAA-NNN.yaml`): id, tarefa,
  pergunta, opções, recomendação, limites do que a aprovação autoriza,
  prazo de validade e `contexto_hash` (sha256 canônico do contexto
  apresentado). Um arquivo por decisão evita conflito de edição.
- **Registro** (`backlog/decisoes/registros/DEC-AAAA-NNN.yaml`): opção
  escolhida, e-mail autenticado, data, hash do contexto e ressalva
  opcional. Revogar ou mudar de ideia é novo registro que substitui o
  anterior (`substitui`), nunca edição do antigo.
- **Validador** `scripts/validar_decisoes_canal.py`: fail-closed para
  opção fora das oferecidas, decisão expirada, hash divergente, e-mail
  não autorizado, pedido inexistente/retirado, duplicata, chave
  desconhecida e padrão de segredo. Roda nos testes e pode rodar no CI.

## Fluxo

1. Agente travado numa decisão A2 registra o pedido via PR normal; a
   plataforma lê e mostra o cartão de decisão.
2. Samuel decide na plataforma; função no servidor valida o token do
   Cloudflare Access (assinatura, audiência e e-mail autorizado) e nunca
   confia em e-mail enviado pelo navegador.
3. A função, com token dedicado guardado só como segredo no servidor,
   abre PR com o registro. Nenhuma chave no front nem no chat.
4. CI valida; revisor independente dá veredito na HEAD exata e mescla.
   Só então a decisão vale; a latência de minutos é o preço do
   fail-closed.
5. O registro central `backlog/decisoes.yaml` continua consolidando a
   decisão A2; o canal não substitui a governança A0–A3.

## Protocolo do watchdog e dos agentes (VTX-307)

- A cada rodada, o watchdog confere PRs de decisão abertos e os envia a
  revisor independente; decisão sem CI verde e merge não destrava nada.
- Decisão recém-mesclada na `main`: despachar a frente que aguardava,
  citando o id `DEC-AAAA-NNN` e a opção escolhida no despacho.
- Antes de executar o passo A2, o agente relê o registro na `main` e
  confere opção, limites e validade; divergência para e reporta.
- Pedido expirado sem resposta volta para Samuel como nova decisão;
  nunca é tratado como aprovação.
- Registro substituído: vale o mais recente mesclado; o anterior fica
  como histórico auditável.

## Checklist

- [ ] Pedido com opções, recomendação, limites e prazo registrados
- [ ] Hash do contexto confere com o apresentado
- [ ] Decisão só após CI verde, veredito na HEAD exata e merge
- [ ] Despacho cita o id da decisão e relê o registro na `main`
