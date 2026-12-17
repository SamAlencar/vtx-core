# Arquitetura — __NOME_DO_PROJETO__

Visão e decisões (Arquiteto). ADRs em [0000-modelo.md](adr/0000-modelo.md).

## Stack

- Expo SDK 58 + React Native 0.88 + React 19.3 + TypeScript strict, fluxo
  gerenciado: `android/` e `ios/` nascem do prebuild a partir do
  `app.json` e não são versionados neste esqueleto.
- Expo Router: rotas são arquivos em `app/`; a tela inicial sintética é
  `app/index.tsx` e o layout raiz é `app/_layout.tsx`.
- Componentes em `src/componentes/`; lógica pura e regras em `src/`,
  testadas com Vitest em `tests/` sem aparelho nem emulador.
- `runtimeVersion` pela política `fingerprint`, para um update OTA nunca
  cair em binário incompatível. OTA em si é publicação e pede A2.

## Fronteiras

- O app é cliente: regra sensível, pagamento e segredo ficam no backend.
  `EXPO_PUBLIC_*` vai embutido no binário e é público.
- Sessão em armazenamento seguro do aparelho quando houver login; nunca em
  variável pública nem em texto puro versionado.
- Permissão do sistema no momento do uso, com motivo; negar não trava o app.
- API consumida só muda de forma aditiva; o app confere a versão mínima.

## Pendências do template

Demanda real de cliente de app e build de preview EAS em conta real não
fazem parte deste esqueleto: são os bloqueios nomeados da VTX-203, com
dono Samuel/comercial. Publicar (preview, loja ou OTA) é A2.

## Contrato de qualidade VTX

<!-- vtx-contract
tipo_projeto: interno
risco: baixo
etapa: planejamento
aplicabilidade: aplicavel
responsavel: "Arquiteto"
evidencia: "Diagrama e decisões registrados neste documento e nos ADRs."
gate: "Revisão de arquitetura antes da primeira implementação."
-->
