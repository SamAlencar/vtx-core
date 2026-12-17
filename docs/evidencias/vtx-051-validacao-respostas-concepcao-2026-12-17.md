# VTX-051 — validação fail-closed das respostas de concepção (2026-12-17)

## Contexto

A VTX-051 segue parcial nomeada: o piloto `plataforma-projetos` executou
o fluxo entre agentes com dado sintético (PRs #4 a #10 do piloto; front e
preview sintéticos), a triagem de concepção do piloto está preparada
(`docs/concepcao-ui/plataforma-projetos/`, PR #632) e o formulário HTML
em etapas com exportação robusta foi mesclado (PRs #658 e #661). O
restante do aceite depende de Samuel como cliente (responder a triagem,
etapas 2/3 e aprovar o desenho — aprovar triagem não aprova a tela) e das
capacidades reais nomeadas (visualização 3D, persistência/identidade/
storage, parser IFC real, Tekto/LLM reais, ações executáveis no front).
Nada disso foi executado nem presumido nesta rodada.

## Lacunas reproduzidas (dado sintético, antes da correção)

Auditoria adversarial do gerador oficial sobre a `main` `a845300e`
reproduziu três desvios fail-open na entrada que alimenta o
direcionamento — justamente o artefato que decide as etapas seguintes:

1. **Seleção múltipla fora dos limites era aceita.** A validação da
   resposta só conferia pertinência às opções: seleção abaixo do
   `minimo_selecoes`, acima do `maximo_selecoes` ou com opção repetida
   (inclusive repetida para fingir o mínimo) passava, embora o HTML
   gerado imponha esses limites. Artefato editado à mão contornava a
   regra que o cliente viu no formulário.
2. **Ordenação parcial ou repetida era aceita.** A exportação do HTML é
   a permutação completa das opções; a validação aceitava lista com uma
   só opção ou com repetição como se fosse a ordenação respondida.
3. **JSON não estrito era aceito em silêncio.** Configuração e respostas
   eram lidas com `json.loads` padrão: chave duplicada ficava com o
   último valor sem aviso (contornando inclusive a detecção de respostas
   conflitantes entre artefatos), `NaN`/`Infinity` — que não são JSON
   válido — eram aceitos, e aninhamento excessivo derrubava a CLI com
   `RecursionError` em vez de erro nomeado com saída 2.

## Correção

- `scripts/formulario_concepcao_ui.py`: `_validar_resposta` impõe
  mínimo/máximo e unicidade na seleção múltipla e permutação completa na
  ordenação; nova leitura `_carregar_json` (configuração e respostas)
  rejeita chave duplicada e `NaN`/`Infinity` com erro nomeado, e a CLI
  trata `RecursionError` como erro de leitura (saída 2).
- `tests/test_formulario_concepcao_ui.py`: dois testes novos — respostas
  múltipla/ordenação fora dos limites recusadas no direcionamento (e a
  permutação completa aceita) e CLI recusando chave duplicada, `NaN`,
  `Infinity` e aninhamento excessivo.
- `knowledge/processos/concepcao-ui-formularios.md`: o contrato
  fail-closed do direcionamento passa a nomear esses limites e a leitura
  JSON estrita.

## Evidência

- Reprodução antes da correção sobre os arquivos da `main`: seleção
  múltipla com 1 de mínimo 3, repetida 3 vezes e acima do máximo
  aceitas; ordenação parcial e repetida aceitas; chave duplicada e
  `NaN` aceitos pelo `json.loads` padrão.
- `python3 -m unittest tests.test_formulario_concepcao_ui`: **27 testes
  OK** localmente (25 anteriores + 2 novos), incluindo os exemplos
  genéricos de descoberta e as respostas sintéticas já versionadas —
  nenhum artefato legítimo existente foi quebrado.
- Ruff indisponível no ambiente local do produtor e suíte completa não
  rodada localmente (declarado; o CI do PR é a evidência integral).
- ROADMAP sem diff esperado: status, título e entregável da VTX-051 não
  mudam; paridade do gerador conferida pelo gate de qualidade do CI,
  sem edição manual do arquivo gerado.

## Correção do revisor independente

- Resposta com item aninhado/não textual (lista dentro da lista em
  seleção múltipla ou ordenação, lista em escolha única) derrubava a
  validação com `TypeError` (tipo não hashável) em vez de erro nomeado
  fail-closed; reproduzido localmente e fechado com guarda de tipo em
  `_validar_resposta`, com casos de regressão (incluindo seleção abaixo
  do mínimo) no mesmo teste.
- CI vermelho só no gate `qualidade`/Gitleaks (`leaks found: 1` no
  histórico completo): fonte identificada com Gitleaks 8.30.1 redigido
  como valor sintético de teste do PR #667 (VTX-302, commit do produtor,
  regra `generic-api-key`), contaminação entre refs alheia a este
  pacote; fingerprint exato registrado em `.gitleaksignore`, sem
  afrouxar regra nem expor valor, como nos precedentes #502/#507/#605.

## Declaração de reuso

- `scripts/formulario_concepcao_ui.py`: reaproveitado e estendido no
  lugar; nenhuma cópia da ferramenta.
- `tests/test_formulario_concepcao_ui.py` e os exemplos sintéticos em
  `knowledge/processos/concepcao-ui/`: reaproveitados como base dos
  casos novos.
- `knowledge/processos/concepcao-ui-formularios.md`: consultado e
  atualizado no contrato existente.
- `docs/concepcao-ui/plataforma-projetos/README.md` e
  `docs/evidencias/vtx-051-triagem-etapa1-2026-12-17.md`: consultados
  para confirmar que a triagem do piloto segue aguardando Samuel e que
  nenhuma resposta foi presumida.
- `backlog/projeto.yaml`, `backlog/2026-12-17.yaml`,
  `knowledge/ROADMAP.md` e `registro/frequencia-acesso/2026-12.jsonl`:
  consultados/reaproveitados para reconciliação e registro.

## Parcial nomeada e limites

A VTX-051 permanece `em andamento`/parcial. Pendências com donos:
Samuel responder a triagem do piloto e conduzir etapas 2/3 até aprovar
o desenho (portão de concepção; sem desenho aprovado não há front
definitivo); visualização 3D, persistência/identidade/storage, parser
IFC real, Tekto/LLM reais e ações executáveis no front dependem das
capacidades/decisões próprias (A2/custo/dado real quando aplicável).
Sem nova A2 executada, custo, publicação, segredo, dado real ou pessoal
ou mudança administrativa. Produtor não mescla nem revisa o próprio PR.
