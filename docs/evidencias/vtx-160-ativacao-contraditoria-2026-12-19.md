# VTX-160 — portão contra ativação contraditória das minutas jurídicas (2026-12-19)

Parcial nomeada (não concluída), status `aguardando` preservado. Rodada
watchdog das 01:50 de 2026-12-19 sobre a main `766cadb0`, fila de 3 PRs
abertos (#818 VTX-083, #817 VTX-158, #812 VTX-285, com revisores), abaixo do
teto de trabalho em andamento de 4 de Samuel (14:49), área disjunta das três
e da frente produtora do ChatGPT, que ainda não abriu PR.

## Lacuna reproduzida (só sintético)

O contrato mesclado de `tests/test_vtx160_documentos_juridicos.py` só exigia
a presença das marcas de minuta não vigente. Sondagem própria com 22
afirmações contraditórias de ativação anexadas ao README do pacote
(publicação/vigência, aprovação do Samuel e de advogado, DPO nomeado e canal
ativo, fornecedor confirmado, coleta de dado real, conformidade declarada,
base legal/retenção definidas, transferência autorizada, contrato assinado,
piloto com usuários reais, VTX-083 ativada, consentimento obtido, canal
operacional, dado real ao provedor de IA, preços/cobrança ativos, inglês,
grafia leet e checklist marcado) passou verde na suíte então vigente (9/9):
a negação e a afirmação contraditória coexistiam sem recusa.

## Correção fail-closed

Mesmo contrato, sem validador novo: `afirmacoes_contraditorias` varre os
quatro documentos do pacote por cláusula (linhas quebradas de um parágrafo
juntas), normalizando caixa, acento, homóglifo, leet, letra espaçada e hífen
interno, e recusa afirmação de publicação, vigência, aprovação, nomeação,
fornecedor, coleta/tratamento de dado real, conformidade, base
legal/retenção, transferência, assinatura, piloto em operação, VTX-083
ativada, consentimento, cobrança ou comunicação à ANPD. Item de checklist
desmarcado e cláusula negada ou pendente seguem prosa de portão legítima;
checklist marcado afirmando ativação é recusado. Espelho no README do pacote
jurídico. Regressão nova com 39 mutações sintéticas recusadas e 10 controles
de prosa de portão aceitos; suíte do arquivo 12/12 local em árvore simulada,
`py_compile` ok, ruff indisponível local declarado (lint no CI).

## Declaração de reuso

- Reaproveitado: o próprio contrato da VTX-160
  (`tests/test_vtx160_documentos_juridicos.py`) e o pacote jurídico em
  `projects/plataforma-projetos/docs/juridico/` — úteis, são o objeto do
  portão; a evidência anterior
  `docs/evidencias/vtx-160-minutas-juridicas-2026-12-17.md` — útil para o
  estado e os donos do restante.
- Consultado: `knowledge/INDEX.md`, `backlog/projeto.yaml`,
  `backlog/2026-12-19.yaml`, `registro/frequencia-acesso/esquema.json` e o
  registro de frequência vigente — úteis para reconciliação e registro.
- Lacuna: nenhum validador genérico de afirmação contraditória reutilizável
  entre pacotes foi encontrado; o padrão de sondagem sintética dos portões
  recentes (VTX-161/VTX-083) foi seguido no mesmo contrato, sem duplicar
  validador.

## Pendência nomeada (inalterada)

Dono Samuel: gatilho comercial e ativação da VTX-083, designação de
encarregado e canal, bases legais e retenção por categoria,
fornecedores/regiões/instrumentos, conferência do inventário contra a
implementação real, revisão por advogado e aprovação expressa para
publicar/adotar. Sem A2 executada, custo, publicação, assinatura, cobrança,
segredo ou dado real/pessoal; só sintético. Produtor não revisa nem mescla o
próprio PR; branch congelada após abrir.
