---
name: "stack-react"
description: "React e Next.js (padrão VTX) — VTX-138, versão do cliente VTX-236 — espelho Copilot do cliente"
applyTo: "**/*.tsx,**/*.jsx"
---

# React e Next.js

Estende `.github/instructions/typescript.mdc`; o checklist de tela está em `.github/instructions/frontend-seguranca.instructions.md`. Os globs pegam também telas Expo do expo-router; ali os itens "Só Next" não valem e manda `.github/instructions/react-native.mdc`.

- Só Next: Server Component por padrão; `"use client"` só no pedaço com estado, evento ou API do navegador.
- Dados sem cascata: buscas independentes em paralelo, `Suspense` para transmitir o que já está pronto.
- Componente pequeno e puro: props dentro, JSX fora; efeito só para sincronizar com algo externo, nunca para derivar estado.
- Lógica reaproveitada vira hook (`useAlgo`) com teste; lista com `key` estável, nunca o índice quando a ordem muda.
- Só Next: pesado (mapa, editor, visualizador) sob demanda com o `dynamic` do Next; imagens e fontes pelos componentes do Next.
- Componentes do design system e tokens existentes; nada de cor ou espaçamento solto.
- Formulário usa o mesmo schema Zod do contrato e bloqueia envio duplo.
- Teste de componente com Vitest e Testing Library; fluxo principal no Playwright com axe.
