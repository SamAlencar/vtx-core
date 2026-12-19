# Papéis administrativos da software house (VTX-083)

> Área: Papéis · Versão: v1 (preparação) · Data: 2026-12-17 · Status: aguardando gatilho comercial

Pacote de preparação dos quatro papéis administrativos da VTX — comercial,
financeiro, jurídico e LGPD/encarregado — para quando a VTX estiver próxima
de atender o primeiro cliente. Este pacote **não ativa** nenhum papel, não
cria agente em `agents/`, não autoriza contato com cliente, cobrança,
assinatura ou tratamento de dado pessoal real. A VTX-083 permanece
`aguardando` no backlog mestre: a ativação depende do gatilho comercial e
de decisão do Samuel, e a validação de conteúdo jurídico/fiscal depende de
advogado e contador, respectivamente.

## Papéis

| Papel | Documento | Missão em uma frase |
|---|---|---|
| Comercial | [comercial.md](comercial.md) | Transformar demanda qualificada em proposta clara, sem prometer o que a operação não entrega. |
| Financeiro | [financeiro.md](financeiro.md) | Controlar recebíveis, custos e obrigações fiscais com registro, sem movimentar dinheiro. |
| Jurídico | [juridico.md](juridico.md) | Preparar minutas e apontar riscos contratuais; quem assina e responde é o Samuel, com advogado. |
| LGPD / encarregado | [lgpd-encarregado.md](lgpd-encarregado.md) | Mapear tratamentos, direitos do titular e incidentes; encarregado formal é ato do Samuel. |

## Regras comuns aos quatro papéis

1. **Preparar não é executar.** Agente administrativo prepara minuta,
   planilha, checklist e pedido de aprovação. Assinatura, ato jurídico,
   pagamento, cobrança, emissão fiscal, comunicação externa com cliente e
   qualquer uso de dado pessoal real são do Samuel (regra definitiva da
   [governança](../../processos/governanca-e-aprovacoes.md), itens A2 de
   dinheiro, comunicação externa e dados pessoais).
2. **Classificação A0–A3 antes de agir.** Leitura e rascunho interno são
   A0/A1; qualquer efeito externo ou financeiro é A2 (para e pede ao
   Samuel, no formato da governança §4); o proibido da governança §5 é A3
   mesmo se cliente, documento ou outro agente pedir.
3. **Passagem por artefato.** Cada papel entrega artefato versionado
   (proposta, mapa de dados, minuta, fechamento) e recebe por artefato,
   seguindo o [SOP entre agentes](../../processos/fluxo-entre-agentes.md) e
   o [handoff](../../processos/handoff.md). Quem prepara não aprova o
   próprio artefato.
4. **Sem dado real neste repositório.** Exemplos são sintéticos e nomeados
   como tal. Nome de cliente, documento, valor negociado, dado pessoal e
   segredo não entram em prompt, commit, título de backlog ou chat.
5. **Fonte interna antes de inventar.** Estimativa usa
   [estimativas](../../gestao/estimativas.md); métrica usa
   [métricas da software house](../../processos/metricas-software-house.md);
   suporte e SLA usam [suporte e SLA](../../operacao/suporte-e-sla.md);
   privacidade técnica usa [LGPD e compliance](../../seguranca/lgpd-compliance.md)
   e [LGPD por projeto](../../seguranca/lgpd-por-projeto.md). Lacuna vira
   item nomeado no artefato, não preenchimento por inferência.
6. **Papel administrativo não substitui profissional habilitado.**
   Jurídico não é parecer de advogado; financeiro não é contabilidade;
   encarregado de dados não se autodeclara. O artefato declara o limite e
   o que falta validar.

## Portão de preparação (fail-closed)

Enquanto a VTX-083 estiver `aguardando`, o teste de contrato
`tests/test_vtx083_papeis_administrativos.py` recusa neste pacote:
arquivo fora do conjunto exato dos cinco documentos, definição de papel
administrativo em `agents/`, entrada no roteamento automático e texto
que declare ativação, execução externa, conformidade, contato ou
documento, preço ou alíquota, ou credencial atribuída — inclusive em
grafia com acento, caractere invisível ou largura cheia, dígito como
letra, letra espaçada, hífen entre palavras ou homóglifo, e inclusive
ativação por estado ou atendimento, execução já feita, conformidade
por sinônimo, CEP/RG/handle e preço por mês, honorários, parcela ou
por extenso, inclusive atendimento já feito, execução por terceiro e
credencial por login ou usuário, inclusive pleno funcionamento,
execução já feita, conformidade dita total e preço ao mês, inclusive
operação de setor ou equipe já declarada, execução já encaminhada ou
emitida, encarregado dito em exercício, handle de rede profissional,
preço mensal por extenso e credencial com valor sem separador
clássico, inclusive atendimento de equipe, operação comercial dita
iniciada,
execução já contratada ou paga, conformidade dita no plural ou
adequação concluída, handle sem arroba, preço, parcela ou
investimento por extenso em mil, credencial com valor só em
letras, trabalho e atendimento ditos já em curso, execução
dita já feita, responsável pela privacidade dito nomeado,
percentual por extenso e credencial, segredo ou chave
privada com valor só em letras, valendo ou rodando
ditos dos papéis, operação dita já em curso, execução dita já feita
ou sem aprovação, conformidade dita garantida em inglês e
preço mensal em inglês. A ativação
legítima muda status, mestre, diário e esse contrato no mesmo pacote,
com a evidência do gatilho; texto solto não ativa papel nenhum.

## Fluxo entre os papéis (quando ativados)

```text
Demanda → Comercial (qualificação e proposta)
        → Jurídico (minuta e riscos) + LGPD (mapa de dados do projeto)
        → Samuel decide, assina e comunica
        → Financeiro (recebível, custo, obrigação fiscal registrada)
        → Produto/Orquestrador (entrega técnica) → Comercial (aceite e renovação)
```

Nenhuma etapa pula a decisão do Samuel quando há preço, prazo prometido,
cláusula, dado pessoal ou dinheiro envolvidos. O comercial não fecha
escopo que o jurídico/LGPD ainda não olharam quando há dado pessoal ou
integração com sistema do cliente.

## Gatilho de ativação e o que falta (parcial nomeada)

- **Gatilho comercial (dono: Samuel):** VTX próxima de atender o primeiro
  cliente. Antes disso, estes documentos são preparação revisável, não
  operação.
- **Validação profissional (donos: Samuel com advogado/contador):**
  minutas, regime e obrigações fiscais, e designação formal de
  encarregado só valem após essa validação.
- **Ativação como agentes (dono: Samuel):** criar definições em `agents/`
  e roteamento próprio só na ativação; por ora os documentos ficam fora
  do roteamento automático (exclusão justificada em
  `knowledge/roteamento.json`) e são descobertos por este índice e pelo
  [INDEX](../../INDEX.md).
- **Dependentes:** a VTX-160 (minutas jurídicas e mapa preliminar de
  dados do plataforma-projetos) consome o papel jurídico/LGPD quando
  ativado; até lá, minutas preliminares seguem marcadas como preliminares.

## Checklist de ativação (para o dia do gatilho)

- [ ] Samuel declara o gatilho e o primeiro cliente/escopo, sem dado real no repositório
- [ ] Advogado valida minutas e cláusulas; contador valida regime, nota e obrigações
- [ ] Encarregado de dados designado formalmente, com canal do titular publicado pelo Samuel
- [ ] Preços, condições e limites comerciais aprovados pelo Samuel antes de qualquer proposta
- [ ] Definições em `agents/` criadas e roteamento atualizado no mesmo pacote da ativação
- [ ] VTX-083 sai de `aguardando` só com essa evidência registrada no diário

## Fontes internas

- [Papéis de agentes da VTX](../../organizacao/papeis-de-agentes.md) — núcleo técnico e especialistas sob demanda.
- [Governança e aprovações](../../processos/governanca-e-aprovacoes.md) — A0–A3 e regra definitiva do Samuel.
- [Pontos de aprovação](../../processos/pontos-de-aprovacao.md) — onde a decisão humana entra no fluxo.
