# Evidência VTX-273 — incremento parcial

Data: 2026-12-15  
Escopo: dependências e lockfiles presentes no repositório `SamAlencar/vtx-core`.

## Implementado nesta branch

- Workflow isolado de supply chain em PR, push na main e agenda semanal.
- OSV-Scanner action oficial v2.7.1 fixada no commit `32d3cd482bdadfb38b186c0ad1b031902d55d932`.
- SBOM CycloneDX 1.6 incluindo todos os pacotes que o scanner consegue extrair.
- Validação estrutural do SBOM e publicação do arquivo como artefato por 30 dias.
- Gate falha se o scanner falhar, reportar vulnerabilidade ou não produzir SBOM.
- Permissão de workflow limitada a `contents: read`; sem segredos ou escrita no repositório.

## Evidência ainda não produzida

Nenhum resultado de execução do workflow desta branch é alegado neste documento. A evidência real será o run do GitHub Actions associado à HEAD do PR. Não registrar número, resultado ou contagem de componentes antes da execução.

## Bloqueios para o aceite integral

- Cobertura além do vtx-core: a VTX-255 foi concluída (PR #467) com inventário operacional vazio válido (nenhum repositório de cliente fora dos pilotos); repositórios futuros entram na varredura quando existirem e forem registrados no inventário privado.
- Allowlist SPDX: falta decisão documentada para classificar licenças de dependências transitivas; desconhecido não equivale a permitido.
- NOTICE: faltam avisos de terceiros reunidos a partir de fontes verificáveis; SBOM não substitui NOTICE.
- Revisão independente e CI verde na HEAD exata continuam obrigatórios antes de merge.
