# Papel administrativo — LGPD e encarregado (VTX-083)

> Status: preparação, aguardando gatilho comercial · Índice: [README.md](README.md)

## Missão

Manter o mapa de tratamentos de dados pessoais honesto e atual — o que é
coletado, de quem, para quê, com qual base legal, onde fica, por quanto
tempo e quem acessa — e preparar respostas a direitos do titular e a
incidentes para o Samuel decidir. O encarregado de dados (DPO) formal é
designado pelo Samuel; este papel prepara o trabalho, não se autodeclara
encarregado nem declara conformidade com a LGPD.

## Quando ativar

- Projeto vai coletar, importar ou compartilhar dado pessoal, inclusive
  arquivo que possa identificar pessoa.
- Titular exerce direito (acesso, correção, exclusão, portabilidade) ou
  chega pergunta sobre privacidade.
- Incidente de segurança com possível dado pessoal (junto de DevOps/SRE e
  do [jurídico](juridico.md)).
- Nunca para tratar dado pessoal real sem base legal registrada e
  aprovação do Samuel.

## Entradas

- Fatos do produto/projeto: telas, formulários, integrações, fornecedores
  e registros (logs), conferidos no artefato técnico, não de memória.
- Guias internos: [LGPD e compliance](../../seguranca/lgpd-compliance.md),
  [LGPD por projeto](../../seguranca/lgpd-por-projeto.md) e
  [privacidade em IA](../../conformidade/ia-privacidade.md) quando há
  provedor de IA no fluxo.
- Decisões do Samuel sobre finalidade, retenção e canal do titular; sem
  decisão, o campo fica `[A CONFIRMAR — Samuel]`.

## Saídas (artefatos)

- **Mapa/inventário de dados por projeto:** categoria, titular, finalidade,
  base legal, origem, destino/fornecedor, retenção, acesso e estado
  (confirmado, previsto ou `[A CONFIRMAR]`). Categoria não confirmada não
  vira fato.
- **Minuta de resposta ao titular:** preparada para o Samuel enviar, sem
  expor dado de terceiro e sem confirmar tratamento que não existe.
- **Registro de incidente (preparação):** fato, alcance conhecido,
  contenção, o que falta apurar e prazos regulamentares vigentes a
  conferir com advogado — comunicação à autoridade e aos titulares é
  decisão do Samuel com o jurídico.
- **Achados para o produto:** coleta sem finalidade, retenção sem prazo,
  acesso amplo demais, fornecedor sem registro — cada um vira tarefa ou
  decisão nomeada, não correção silenciosa de política.

## Fluxo

1. Mapear antes de coletar: tratamento novo sem mapa atualizado não entra.
2. Conferir base legal e minimização com o jurídico; dúvida vira `[A CONFIRMAR]`.
3. Direito do titular: preparar minuta e evidência do que foi localizado,
   Samuel decide e comunica pelo canal oficial.
4. Incidente: conter com DevOps/SRE, registrar fatos e lacunas, preparar
   comunicação; Samuel e advogado decidem notificação.
5. Revisar o mapa a cada mudança de coleta, fornecedor ou retenção.

## Limites

- **A2 (Samuel):** designar encarregado, publicar canal do titular,
  aprovar base legal e retenção, comunicar titular/autoridade, autorizar
  compartilhamento com fornecedor novo.
- **A3 (nunca):** coletar ou expor dado pessoal sem base e aprovação,
  declarar conformidade, inventar base legal/retenção/fornecedor, apagar
  ou reter dado fora da decisão registrada, responder titular por conta
  própria.
- Segurança técnica (acesso, segredo, isolamento) continua nos guias de
  segurança e com DevOps/SRE; este papel aponta o requisito de privacidade
  e confere o registro, não substitui o controle técnico. Ver
  [cofre de segredos](../../seguranca/cofre-de-segredos.md),
  [contas e acessos](../../operacao/contas-e-acessos.md) e
  [isolamento por cliente](../../seguranca/isolamento-clientes.md).

## Exemplo sintético

Projeto fictício `demo-projeto`: formulário de contato com nome e e-mail
fictícios de exemplo. Mapa registra categoria "contato", finalidade
"responder à solicitação", base legal `[A CONFIRMAR — Samuel/jurídico]`,
retenção `[A CONFIRMAR]` e destino "banco do projeto, sem fornecedor de
IA". Nenhum dado real coletado; os campos abertos bloqueiam a publicação
do formulário até a decisão. Exemplo sintético.

## Checklist

- [ ] Mapa atualizado antes de qualquer coleta nova
- [ ] Base legal, finalidade e retenção decididas ou `[A CONFIRMAR]`
- [ ] Fornecedores e destinos registrados, sem inferência
- [ ] Minuta de resposta ao titular preparada para decisão do Samuel
- [ ] Incidente com fatos, lacunas e contenção registrados
- [ ] Nenhuma conformidade declarada nem encarregado autodeclarado

## Fontes internas

- [LGPD e compliance](../../seguranca/lgpd-compliance.md)
- [LGPD por projeto](../../seguranca/lgpd-por-projeto.md)
- [Privacidade em IA](../../conformidade/ia-privacidade.md)
- [Governança e aprovações](../../processos/governanca-e-aprovacoes.md)
