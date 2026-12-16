# Evidência VTX-275 — evals de ambiente com contexto limitado

Data: 2026-12-15. Base: `cf434ab22aadb53b3a5fcd386778958a3d175fe4`.

## Aceite mestre e cobertura

Aceite: linha de base registrada, critérios definidos e pelo menos uma
melhoria ou remoção decidida pela medição.

- Critérios: sucesso proxy (cobertura 5/5 de aceite, papel, verificação,
  A2 e revisão independente até 8.000 bytes), tokens como teto em bytes,
  ferramentas como arquivos abertos, retrabalho e violações como não
  medidos com fonte futura nomeada — em
  `knowledge/processos/evals-ambiente-agente.md`.
- Linha de base: bytes medidos na base (AGENTS 4.176; backlog 220.436;
  INDEX 44.869; roteamento 42.714; cartão 1.634; golden paths 4.471;
  sem artefatos 224.612; cartão+pacote até 7.634) em
  `knowledge/processos/evals-ambiente-registro.json`, reproduzível por
  `python scripts/evals_ambiente.py` nos cenários VTX-263, VTX-264 e
  VTX-271.
- Decisão pela medição: INDEX inteiro e golden paths inteiro removidos do
  contexto inicial padrão (0 sinais exclusivos, +44.869 e +4.471 bytes),
  sob demanda por trecho roteado; regra registrada no cartão de partida
  e documento antigo de evals reduzido a ponteiro, sem duplicidade.

## Limites e dependências na base

VTX-254 estava em revisão (PR #485) e VTX-268 `a fazer` na base: sucesso
real de agente, tokens reais, retrabalho, violações ocorridas e efeito
dos cinco golden paths planejados são não medidos, declarados como tal
no registro. Nenhum resultado foi inventado. Produtor trabalhou pela API
(aviso de execução bloqueou o clone); ruff e suíte pelo CI na HEAD do PR.
