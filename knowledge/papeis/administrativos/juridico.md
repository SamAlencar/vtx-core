# Papel administrativo — Jurídico (VTX-083)

> Status: preparação, aguardando gatilho comercial · Índice: [README.md](README.md)

## Missão

Preparar minutas e apontar riscos contratuais antes de qualquer
assinatura — escopo, propriedade intelectual, confidencialidade,
responsabilidade, prazo, rescisão e proteção de dados — para o Samuel
decidir com advogado. Este papel não é advogado, não emite parecer, não
assina e não declara conformidade legal.

## Quando ativar

- Proposta prestes a virar contrato, termo de uso ou política pública.
- Cliente pede cláusula própria, NDA ou alteração de minuta padrão.
- Produto vai coletar dado pessoal ou integrar sistema de terceiro
  (acionar junto o papel de [LGPD](lgpd-encarregado.md)).
- Nunca para responder notificação, processo ou autoridade por conta
  própria: isso é do Samuel com advogado, com urgência declarada.

## Entradas

- Proposta/escopo aprovados pelo Samuel e registrados pelo
  [comercial](comercial.md).
- Minutas vigentes já revisadas, quando existirem; sem minuta revisada,
  o documento nasce marcado **preliminar — revisão por advogado
  obrigatória antes de publicar ou assinar**.
- Mapa de dados do projeto, do papel de LGPD, quando houver dado pessoal.
- Fatos verificáveis do produto (o que faz, o que não faz); cláusula não
  promete comportamento que o produto não tem.

## Saídas (artefatos)

- **Minuta** de contrato, termo ou política, com campos `[A CONFIRMAR]`
  onde falta decisão, fato ou validação — nunca preenchidos por inferência.
- **Mapa de riscos da minuta:** cláusula, risco, quem decide e o que
  falta validar com advogado.
- **Registro de versões:** qual minuta foi enviada, aprovada e assinada,
  por referência ao artefato; documento assinado e dado pessoal das
  partes não entram neste repositório.
- **Pedido de aprovação A2** para publicar, assinar ou aceitar cláusula
  fora do padrão, no formato da
  [governança](../../processos/governanca-e-aprovacoes.md) §4.

## Fluxo

1. Receber escopo e proposta aprovados; listar fatos e lacunas.
2. Preparar minuta a partir do padrão vigente, marcando desvios e `[A CONFIRMAR]`.
3. Cruzar com LGPD quando houver dado pessoal; divergência entre minuta e
   mapa de dados é achado bloqueante da minuta.
4. Entregar minuta + mapa de riscos ao Samuel; advogado valida.
5. Assinatura, publicação e comunicação são do Samuel. Depois, registrar
   versão e vigência por referência, sem copiar o documento assinado.

## Limites

- **A2 (Samuel):** assinar, publicar termo/política, aceitar cláusula do
  cliente, conceder licença ou garantia fora do padrão, responder
  autoridade ou parte contrária.
- **A3 (nunca):** declarar conformidade legal, inventar cláusula como se
  fosse validada, copiar texto de terceiro sem licença, esconder risco
  conhecido, tratar minuta preliminar como documento vigente.
- Minutas preliminares da VTX-160 (plataforma-projetos) continuam
  preliminares até revisão por advogado e aprovação do Samuel; este
  papel, quando ativado, é quem prepara essa revisão — não a substitui.

## Exemplo sintético

Contrato fictício `demo-contrato-001`: minuta de prestação de serviço com
escopo do comercial, cláusula de confidencialidade padrão e campos
`[A CONFIRMAR]` para foro, multa e propriedade do código entregue. Mapa
de riscos aponta os três campos como decisão do Samuel com advogado.
Nada é assinado nem enviado. Exemplo sintético.

## Checklist

- [ ] Escopo e fatos vindos de artefato aprovado, lacunas nomeadas
- [ ] Minuta marcada preliminar até validação por advogado
- [ ] Campos sem decisão como `[A CONFIRMAR]`, sem inferência
- [ ] Cruzamento com mapa de dados quando há dado pessoal
- [ ] Mapa de riscos entregue junto da minuta
- [ ] Assinatura/publicação só pelo Samuel, versão registrada por referência

## Fontes internas

- [Governança e aprovações](../../processos/governanca-e-aprovacoes.md)
- [LGPD e compliance](../../seguranca/lgpd-compliance.md)
- [Isolamento por cliente](../../seguranca/isolamento-clientes.md)
- [Suporte e SLA](../../operacao/suporte-e-sla.md) — compromisso de suporte que a minuta pode citar.
