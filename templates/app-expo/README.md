# __NOME_DO_PROJETO__

App Expo gerado pelo template de app da VTX
(`scripts/bootstrap_projeto.sh --tipo app-expo`).

- Expo SDK 58, React Native 0.88, React 19.3, TypeScript strict e
  Expo Router (rotas em `app/`). Versões fixadas no `package.json` e no
  `package-lock.json`; módulo nativo novo entra com `npx expo install`,
  nunca com versão chutada.
- Tela e componente sintéticos (`app/index.tsx`,
  `src/componentes/CartaoExemplo.tsx`) e lógica pura testável em
  `src/exemplo.ts`. Troque pelo primeiro fluxo real do cliente.
- Sem conta, projeto EAS, `projectId`, credencial de assinatura, loja ou
  dado real: este esqueleto é preparação, não publicação.

## Comandos

```bash
npm ci
npm start              # Expo Go ou build de desenvolvimento
npm run lint
npm run typecheck
npm test
```

## Onde mexer

| O quê | Arquivo |
|---|---|
| Rotas e telas | `app/` |
| Componentes | `src/componentes/` |
| Lógica pura e regras | `src/` (teste em `tests/`) |
| Nome, slug, scheme e plugins | `app.json` |
| Perfil de build de preview | `eas.json` |
| Variáveis públicas de exemplo | `.env.example` |

Agentes: leia [AGENTS.md](AGENTS.md).

## Build de preview (EAS) — só com aprovação

O `eas.json` traz **só** o perfil `preview` como modelo (distribuição
interna, APK no Android, simulador no iOS). Ele não está ligado a conta
nenhuma: falta o `extra.eas.projectId`, que só nasce quando o Samuel
autorizar (A2) criar ou usar a conta/projeto EAS real. Com essa aprovação,
o passo a passo é:

1. `npx eas-cli login` na conta autorizada (nunca commitar credencial;
   o `.gitignore` já ignora `credentials.json`, keystore Android,
   chave/provisioning iOS, os arquivos de configuração do Firebase e
   JSON de conta de serviço, em qualquer caixa, gerados por build com
   credenciais locais; desde o esqueleto 1.0.2 também JSON do Firebase
   Admin SDK, chave privada genérica, `credentials`/`secrets` em
   YAML/TOML, propriedades de assinatura Android e backup de editor;
   desde o 1.0.3 também `password`/`passwd`, a mesma classe em
   `.properties`/`.xml`/`.conf`/`.cfg`, chave de acesso/assinatura,
   arquivo compactado da classe, `*.env` simples, `*.log`,
   `.sentryclirc` e `AuthKey_*` sem `.p8`).
2. `npx eas-cli init` para gerar o `projectId` do projeto real e commitar
   só esse identificador no `app.json`.
3. `npx eas-cli build --profile preview --platform android` (e `ios`
   quando houver como testar) e registrar o link/artefato na evidência da
   entrega.
4. Perfis `production`, envio às lojas (`submit`), OTA e contas de
   desenvolvedor Apple/Google são decisões novas do Samuel (A2); não
   entram neste template.

Build local (`npx eas-cli build --local`) é a alternativa sem cota da
nuvem; iOS local exige macOS com Xcode.

## Limites deste esqueleto

- Não prova demanda de cliente, aceite em aparelho real, desempenho nem
  prontidão para loja. Sem cliente de app real, o template fica em
  preparação.
- `EXPO_PUBLIC_*` é público (vai embutido no binário): segredo fica no
  backend, sessão em armazenamento seguro do aparelho e regra sensível ou
  pagamento no servidor.
- Permissão do sistema só é pedida no momento do uso, com o motivo; negar
  não pode travar o app. Rede ruim é o normal: toda leitura tem estado de
  carregando, erro e vazio, com nova tentativa.
- Os `overrides` do `package.json` fixam `argparse` 3 (licença PSF-2.0,
  na allowlist VTX) e `minimatch` 11.0.13 ou maior (correção de
  vulnerabilidade transitiva do Expo); não remova sem rodar o gate de
  licenças e o `npm audit`.
- Código nativo próprio ou sair do fluxo gerenciado (`android/`/`ios/`
  versionados) exige ADR.

## Hook de segredos

Instale uma vez: `pip install pre-commit && pre-commit install`. O hook roda [gitleaks](https://github.com/gitleaks/gitleaks) 8.30.1 antes de cada commit (`.pre-commit-config.yaml`). Não use `--no-verify`.
