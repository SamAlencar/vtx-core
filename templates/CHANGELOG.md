# Changelog dos templates

Mudanças no conjunto compartilhado gerido por `scripts/sincronizar_regras.py` registram versão, motivo e impacto em cliente existente. O marcador `.vtx/template-version` identifica a versão aplicada desse conjunto; esqueletos específicos são copiados no bootstrap e exigem migração manual quando incompatíveis. Cliente defasado é avisado na ressincronização, nunca atualizado em silêncio.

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
