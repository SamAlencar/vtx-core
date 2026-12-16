# VTX-271 — validação e uso operacional da matriz de capacidade

Base: `main` `55ce5fe5` em 2026-12-15. Aceite mestre: três tarefas reais
classificadas sem ambiguidade e pacote de contexto com perfil explícito
coerente; testes verificam alinhamento entre documento e código.

## O que já existia

- Matriz em `knowledge/processos/capacidade-e-escalacao.md` com perfis
  pequeno/médio/grande, regras, gatilhos de escalação e tabela operacional
  (contexto mínimo, ferramentas/evidências, lote máximo inicial e gatilho
  de decomposição/escalação) por tarefa.
- `scripts/pacote_contexto.py` com `PERFIL_POR_TAREFA` explícito e
  justificado, sem inferir perfil do tamanho P/M/G de tarefa não
  classificada.
- Regressão do PR #247 executando o pacote real de VTX-271, VTX-276 e
  VTX-300 (perfil médio nas duas tabelas da matriz).

## Validação adicional deste fechamento

Quatorze tarefas reais classificadas, cada uma exatamente uma vez na lista,
na tabela operacional e no código: pequeno — VTX-263, VTX-264, VTX-283;
médio — VTX-252, VTX-255, VTX-260, VTX-266, VTX-267, VTX-269, VTX-271,
VTX-272, VTX-273, VTX-276, VTX-300. Testes novos em
`tests/test_pacote_contexto.py` verificam:

- sem duplicidade nem tarefa extra entre documento, tabela operacional e
  `PERFIL_POR_TAREFA`;
- janela de contexto de cada perfil coerente com a tabela de perfis e
  justificativa não vazia;
- toda tarefa classificada existe no backlog mestre; VTX-252 (segredos) e
  VTX-273 (supply chain) nunca abaixo de médio e com revisão independente
  na justificativa;
- pacotes reais adicionais de perfil pequeno (VTX-263 e VTX-264) gerados
  por `scripts/pacote_contexto.py` com perfil explícito, aceite e limite
  de 6000 caracteres, somando-se aos pacotes médios reais de VTX-271,
  VTX-276 e VTX-300 já cobertos.

## Uso operacional registrado

Em 2026-12-15 a coordenação despachou frentes em tarefas classificadas
nesta matriz como médio (VTX-252 na frente de qualidade/segurança,
VTX-266 na frente de catálogo e a própria VTX-271 a produtor subagente),
com tarefa inteira por conversa, revisão independente e produtor sem
mesclar o próprio PR — as regras de escalação e de não autoaprovação da
matriz aplicadas na operação. Tarefas fora da matriz seguem exigindo
classificação registrada antes da execução; o pacote declara
"não classificado" em vez de inferir.

## Limites nomeados

- Limites de lote e janelas são guardrails iniciais, não capacidade
  medida de nenhum agente concreto; revisáveis só com evidência de
  execução.
- VTX-255, VTX-260, VTX-267, VTX-269 e VTX-283 estão classificadas, mas as notas
  atuais no mestre não trazem o marcador `Aceite:`, então o pacote falha
  fechado para elas até os donos dessas tarefas restaurarem o aceite;
  este fechamento não inventa aceite alheio.
- Nenhum perfil grande está atribuído a tarefa real hoje; o perfil existe
  para análise ampla e revisão, sem autoaprovação.
