# VTX-251 — retenção segura de bundles (parcial nomeada, 2026-12-16)

Base: `main` 645423cc. O ensaio local de restauração em repositório
descartável já estava na `main`
(`docs/evidencias/vtx-251-ensaio-restauracao-2026-12-16.md`); este
incremento fecha o mecanismo de retenção da classe A, que era só proposta
documentada, sem decidir destino externo, manifesto real nem metas
RPO/RTO (custo segue A2 de Samuel).

## O que foi implementado

- `scripts/backup.py`: política GFS configurável
  (`--retencao-diarios` 7, `--retencao-semanais` 4, `--retencao-mensais` 3
  por padrão, relativos ao snapshot mais recente; mantém o mais novo de
  cada dia/semana ISO/mês nas janelas).
- **Simulação por padrão**: sem `--aplicar-retencao`, nada é apagado e o
  relatório JSON registra `retencao.modo=simulacao` e `removeria`.
- Com `--aplicar-retencao`: remove só bundles datados do próprio
  repositório fora da retenção; nunca o mais recente nem o snapshot
  recém-criado; nome não reconhecido é preservado e listado.
- Política inválida (menos de 1 diário) falha antes de qualquer backup.

## Evidência real (ensaio local descartável, dados sintéticos)

Origem Git local sintética, destino com 3 bundles antigos datados
(2026-10-01, 2026-11-01, 2026-12-01), política forçada 1/0/0:

1. Simulação: `status=ok`, `modo=simulacao`, `removeria` com os 3 antigos,
   nenhum arquivo apagado; restauração validada, RTO observado 0,163 s,
   bundle de 333 bytes.
2. `--aplicar-retencao`: `modo=aplicada`, removidos os 3 antigos e o
   snapshot da simulação (mesmo dia, política de 1 diário); restou só o
   snapshot recém-criado e protegido; RTO observado 0,155 s.

Tempos de repositório sintético minúsculo não são meta/SLA.

## Testes

`tests/test_backup.py`: 4 testes novos de retenção (GFS em 30 dias,
nunca remove o mais recente, política inválida falha fechado, simulação
não apaga e aplicação só remove excedente do próprio repositório
preservando nome não reconhecido) — 14/14 no arquivo.

## Pendências nomeadas (VTX-251 segue em andamento)

- Manifesto real autorizado e destino externo independente já disponível
  (dono: Samuel; destino com custo é A2).
- Classificação/frequência/retenção por classe validada em operação e
  metas de RPO/RTO por classe (dono: Samuel).
- Inventário/cobertura de ativos fora do Git (classes B–E) e restauração
  operacional completa documentada com desvios observados.

Sem custo, conta, credencial, segredo, dado pessoal ou alteração de
produção. Produtor não mescla o próprio PR.
