# Changelog dos templates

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
