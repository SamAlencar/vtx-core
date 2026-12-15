# Changelog dos templates

## 2026-12-15 — conjunto compartilhado 1.1.0

- Atualizadas as instruções de uso geridas para explicitar o perfil do projeto e os contratos condicionais dos artefatos, preservando os portões A0–A3 e a revisão independente.
- Tipos afetados: python, api, site e web, pois o arquivo gerido `docs/instrucoes-de-uso.md` é sincronizado para os quatro esqueletos.
- Impacto em clientes já gerados: nenhuma atualização automática. A próxima sincronização explícita poderá substituir o arquivo gerido após backup; revisar diferenças locais antes de aplicar.

## 2026-12-15 — esqueleto python 1.1.0

- Adicionado `docs/perfil-projeto.yaml` e contratos condicionais de arquitetura, plano, runbook, suporte e instruções.
- Perfil interno/baixo/planejamento mantém runbook e suporte como não aplicáveis mediante justificativa; perfil cliente, risco alto ou etapa de operação ativa os gates correspondentes.
- Impacto em projetos já gerados: nenhum arquivo é alterado automaticamente. Aplicar os novos documentos e preencher o perfil manualmente ou gerar um novo projeto; validar os contratos antes de uso.


Mudanças no conjunto compartilhado gerido por `scripts/sincronizar_regras.py` registram versão, motivo e impacto em cliente existente. O marcador `.vtx/template-version` identifica a versão aplicada desse conjunto; esqueletos específicos são copiados no bootstrap e exigem migração manual quando incompatíveis. Cliente defasado é avisado na ressincronização, nunca atualizado em silêncio.

## 2026-12-14 — esqueleto site (sem bump do conjunto compartilhado)

- Alinhado `templates/site` ao Next.js 16.5.1: README e `eslint-config-next` passam a acompanhar `next` 16.5.1; ESLint usa os exports flat-config oficiais `core-web-vitals` e `typescript`, sem `FlatCompat`.
- Tipo afetado: `site`. `templates/web-next` permanece em Next.js 15 e não foi alterado.
- Impacto em clientes já gerados: nenhum update automático; a adoção exige migração manual do pacote, lockfile e `eslint.config.mjs` para o contrato Next.js 16. Validar build e lint antes de publicar.

## 1.0.0 — 2026-12-13

- Baseline inicial SemVer do conjunto compartilhado gerido.
- Adicionado marcador `.vtx/template-version` aos projetos gerados e ressincronizados.
- Impacto em clientes existentes: na próxima sincronização explícita, o marcador será criado e a saída informará a versão aplicada. Nenhum arquivo de cliente é alterado automaticamente.
- Arquivos específicos de `templates/api`, `templates/site`, `templates/web-next` e `templates/projeto` não são atualizados pela rotina de ressincronização; mudanças nesses esqueletos exigem avaliação e migração manual conforme o changelog.

## 2026-12-12

- Registro inicial do changelog e do aviso de defasagem.

## Versionamento individual dos esqueletos — baseline 1.0.0

- Criados marcadores SemVer independentes em `templates/projeto/VERSION`, `templates/api/VERSION`, `templates/site/VERSION` e `templates/web-next/VERSION`.
- Inventário inicial em `templates/INVENTARIO.json`: separa arquivos de `templates/projeto` sincronizados por `GERIDOS` dos arquivos versionados pelo esqueleto; os demais três esqueletos são versionados individualmente.
- Impacto em clientes existentes: nenhum projeto é atualizado automaticamente. Novos bootstraps recebem o marcador do esqueleto escolhido; migrações em projetos já criados permanecem explícitas e documentadas.
