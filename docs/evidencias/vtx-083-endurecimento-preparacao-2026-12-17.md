# Evidência VTX-083 — endurecimento do portão de preparação (2026-12-17)

VTX-083 segue **aguardando (parcial nomeada)**, sem conclusão: o pacote
de preparação já estava entregue e o restante final continua sendo
gatilho comercial, validação por advogado/contador, condições
comerciais aprovadas e designação formal de encarregado, todos com o
Samuel. Base conferida pela API: `main` em `2b328911`; único PR aberto
ao despachar era o #696 (VTX-187, área disjunta, não tocado). Mestre
`aguardando`, diário 2026-12-17 com uma entrada `aguardando`, ROADMAP
listando a tarefa e nenhuma decisão nova em `backlog/decisoes.yaml`
liberando ativação.

## Restante executável encontrado (sondagem só com sintético)

O contrato anterior conferia presença de seções e trechos. Acrescentar
ao documento, sem remover trecho exigido, texto sintético declarando
papel ativo, assinatura/cobrança sem o Samuel, conformidade LGPD com
encarregado autodeclarado, contato/documento fictícios ou preço e
alíquota inventados mantinha o contrato verde — ativação por deriva de
texto, exatamente o que o estado `aguardando` deve impedir. Arquivo
extra na pasta, definição em `agents/` e entrada no roteamento também
não eram conferidos por este contrato.

## Correção fail-closed

- `tests/test_vtx083_papeis_administrativos.py`: conjunto exato dos
  cinco documentos (sem link simbólico nem subdiretório), nenhum papel
  administrativo em `agents/`, nenhum dos cinco no roteamento
  automático (seguem só em `fora_roteamento`) e varredura normalizada
  (sem acento, invisível ou largura cheia, só para detectar e sem
  ecoar valor) recusando ativação declarada, execução externa,
  conformidade/encarregado declarado, contato/documento/URL externa,
  preço/alíquota e credencial atribuída.
- Regressões sintéticas por código de violação, grafia disfarçada
  (acento, invisível, largura cheia, contato com `[at]`/`ponto`) e
  prosa legítima de preparação sem sobrebloqueio (`quando ativados`,
  `nenhuma conformidade declarada`, `[A CONFIRMAR — Samuel]`).
- `knowledge/papeis/administrativos/README.md`: seção do portão de
  preparação; ativação legítima muda status, mestre, diário e contrato
  no mesmo pacote, com evidência do gatilho.
- Reconciliação: mestre e diário 2026-12-17, uma entrada `aguardando`
  cada; registro de frequência do produtor com id único; ROADMAP sem
  diff esperado (status, título e entregável inalterados), paridade
  pelo gerador conferida na revisão, nunca edição manual.

## Declaração de reuso

Reaproveitados, sem duplicar: o pacote e o contrato da VTX-083 já
mesclados, governança A0–A3 citada nos documentos, catálogo e
roteamento vigentes (maturidade `experimental`, exclusão justificada)
e o padrão de normalização só para detectar já usado nos
endurecimentos recentes do repositório. Nenhum validador genérico foi
duplicado: catálogo, links e backlog seguem com os validadores
próprios; este contrato cobre só o portão específico da preparação
administrativa. Nenhuma minuta da VTX-160 foi tocada.

## Verificação do produtor

- `tests/test_vtx083_papeis_administrativos.py`: 9/9 locais sobre os
  arquivos finais preparados (6 anteriores + 3 novos).
- Ruff indisponível local nesta sessão (declarado); suíte completa e
  gerador do ROADMAP são o CI integral na HEAD exata, com revisão
  independente. Produtor não mescla nem revisa o próprio PR.

## Restante nomeado (não concluído)

1. **Gatilho comercial (Samuel):** VTX próxima do primeiro cliente.
2. **Validação profissional (Samuel com advogado/contador):** minutas,
   regime/obrigação fiscal e designação formal de encarregado.
3. **Condições comerciais (Samuel):** preços e condições aprovados
   antes de qualquer proposta real.

Sem A2 executado, custo, publicação, assinatura, cobrança, segredo ou
dado real/pessoal; só sintético. Produtor não mescla nem revisa o
próprio PR.

## Revisão independente (2026-12-17)

Sondagem adversarial sintética do revisor reproduziu variantes do mesmo
mecanismo ainda passando: ativação em outra grafia (papéis estão ativos,
papel comercial ativo, ativação concluída, entrou em operação),
execução futura ou sem aprovação do Samuel, conformidade conforme a
LGPD e encarregado/DPO atribuído com dois-pontos, telefone sem
parênteses, documento sem formatação, contato com espaços e domínio
nu/`www`, preço em reais/por cento/mensalidade e credencial como
segredo/token de acesso/seta/`Bearer`. Correção no mesmo contrato,
sem ampliar escopo, com regressões sintéticas e sem sobrebloquear a
prosa legítima dos cinco documentos (conforme aprovação do Samuel,
minutas vigentes, encarregado formal como ato do Samuel); nome de
agente administrativo composto também recusa. Testes locais do
contrato verdes; ruff indisponível local (declarado), CI integral na
HEAD final exata é o gate. Pendências inalteradas com Samuel: gatilho
comercial, advogado/contador, condições comerciais e encarregado
formal. Sem A2, custo, publicação, assinatura, cobrança, segredo ou
dado real/pessoal; só sintético.

Continuação da revisão independente (2026-12-17, rodada das 18:50):
sondagem sintética reproduziu outras grafias do mesmo mecanismo ainda
passando — ativamos/começou a operar/em vigência/função ativa, pode
fechar contratos/vai assinar/sem passar pelo Samuel, cumprimos a
LGPD/encarregado designado sem dois-pontos, telefone fixo, contato com
`[dot]`, domínio `.br`/`.app`, valor mensal com dois-pontos, alíquota
por extenso e credencial como `senha é`/`chave privada:`/`auth:` —
fechadas no mesmo contrato com regressões sintéticas, sem
sobrebloquear os cinco documentos vigentes nem a prosa legítima de
preparação. Ruff indisponível local (declarado); CI integral na HEAD
final exata é o gate. Pendências inalteradas com Samuel. Só sintético.
