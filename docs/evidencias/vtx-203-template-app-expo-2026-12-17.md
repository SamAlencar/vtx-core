# VTX-203 — template de app Expo: preparação (17/12/2026)

## Entrega

Pacote executável de preparação entregue inteiro em
`templates/app-expo/` (quinto esqueleto, versão 1.0.0), sem A2, custo,
publicação, conta nova, segredo ou dado real. A VTX-203 segue **parcial
nomeada (não concluída)**, status `em andamento` no mestre e no diário:
não há cliente de app real e nenhum build de preview EAS foi executado.

## Aceite versus evidência

| Critério do mestre | Evidência |
|---|---|
| Evitar inventar estrutura no primeiro app | Esqueleto opinativo: Expo SDK 58, React Native 0.88.2, React 19.3.1, TypeScript strict, Expo Router (`app/_layout.tsx`, `app/index.tsx`), componente sintético em `src/componentes/` e lógica pura em `src/exemplo.ts` |
| CI com lint, typecheck e testes | `.github/workflows/ci.yml` do template (gitleaks, `npm ci`, lint, typecheck, testes, audit de produção) e jobs `app-expo`/`app-expo-gerado` no CI do vtx-core, inclusive na matriz de `npm audit` |
| Build de preview EAS no plano gratuito | **Não executado.** `eas.json` traz só o perfil `preview` como modelo (distribuição interna, APK Android, simulador iOS), sem conta, projeto ou `projectId` real; passo a passo e portão de aprovação no README do template |
| Só entra na frente com demanda real de app | Demanda real não existe ainda; a preparação foi despachada pela regra de Samuel de 2026-12-16 23:22 (tarefa pendente executável vai para as frentes/subagentes) e o restante ficou nomeado abaixo |

Overrides de supply chain no `package.json`: `argparse` 3 (PSF-2.0, na
allowlist de licenças; a linha 2 transitiva do `js-yaml` do Expo é
Python-2.0, fora da allowlist e sem exceção A2) e `minimatch` 11.0.13 ou
maior (vulnerabilidade moderada transitiva via `@expo/fingerprint`).
`NOTICE` regenerado pelo validador oficial de licenças com o novo
lockfile, sem exceção A2 nova.

Contrato automatizado: `tests/test_vtx203_template_app_expo.py` (arquivos
obrigatórios, inventário, scripts e versões fixadas, `app.json` sem
projeto real, `eas.json` só preview, ausência de segredo/placeholder
perigoso, CI, README e parcial nomeada no backlog/diário). O bootstrap
ganhou `--tipo app-expo` no padrão dos outros esqueletos, com nome de
pacote npm, `slug`/`scheme` saneados (minúsculas, só letras,
números e hífen — correção da revisão independente: nome com `_`/`.`
aceito pelo npm gerava slug/scheme inválido no Expo) e validação dos contratos
documentais no projeto gerado.

## Inventário, catálogo e índice

- `templates/INVENTARIO.json`: quinto esqueleto `app-expo` 1.0.0 com os
  31 arquivos versionados individualmente; validador e testes de
  inventário/contratos passam de quatro para cinco esqueletos.
- `templates/CHANGELOG.md` e `templates/app-expo/CHANGELOG.md`: entrada
  1.0.0 com impacto (nenhum projeto gerado é atualizado automaticamente).
- Catálogo documental: nenhum registro novo — o catálogo cobre
  `knowledge/*.md` e este pacote não cria documento lá; a evidência entra
  na lista de evidências do `knowledge/INDEX.md`.
- ROADMAP: somente pelo gerador oficial (`scripts/gerar_roadmap.py`),
  com paridade conferida antes do push.

## Restante nomeado (parcial)

- Samuel/comercial: demanda real de cliente de app (quem usa, plataformas,
  fluxos e aceite em aparelho real). Sem ela, o template não vira entrega
  nem a tarefa conclui.
- Samuel: conta/projeto EAS reais e aprovação (A2) para gerar o
  `projectId`, rodar o build de preview no plano gratuito e registrar o
  artefato; perfis de produção, envio às lojas, OTA e contas de
  desenvolvedor Apple/Google são decisões novas.
- Depois da demanda: trocar a tela sintética pelo primeiro fluxo real,
  com teste em aparelho e revisão do perfil de projeto/documentos.

## Declaração de reuso

- `backlog/projeto.yaml` (VTX-203) — objetivo, entregável, critério de
  aceite e a condição de demanda real.
- `templates/api/` (VTX-202) — padrão de esqueleto: documentos com
  contrato condicional, AGENTS.md com governança A0–A3, CI com gitleaks
  pinado, ESLint/Vitest e versões de ferramentas já usadas no repositório.
- `knowledge/ferramentas/mobile/expo.md` (VTX-105) — Expo como padrão
  quando o ADR escolher React Native, build local/EAS Free,
  `runtimeVersion` por fingerprint, `EXPO_PUBLIC_*` público e contas de
  loja/plano pago como A2.
- `templates/projeto/.cursor/rules/stacks/react-native.mdc` — Expo Router,
  `npx expo install`, rede ruim como normal, permissão no momento do uso
  e acessibilidade, incorporados ao AGENTS.md do template.
- `scripts/bootstrap_projeto.sh` e `scripts/validar_inventario_templates.py`
  — rotas existentes de geração e inventário, estendidas ao quinto tipo
  sem duplicar mecanismo.
- `registro/frequencia-acesso/README.md` — registro de frequência do
  produtor em `registro/frequencia-acesso/2026-12.jsonl`.

## Limites

Preparação com exemplo sintético: não comprova demanda, aceite em
aparelho real, desempenho, custo de build nem prontidão para loja. As
versões do ecossistema Expo foram fixadas na linha do SDK 58 vigente e o
lockfile foi gerado e exercitado localmente (lint, typecheck e testes do
projeto gerado); o build de preview continua dependendo de conta real.
Produtor não mescla nem revisa o próprio PR; revisão independente confere
CI e veredito na HEAD final exata.
