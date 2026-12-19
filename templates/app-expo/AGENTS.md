# AGENTS.md — __NOME_DO_PROJETO__

App de cliente da VTX em Expo/React Native. Idioma: pt-BR. Trabalho vira
artefato aqui; não fica só na conversa.

## Como começar

1. Identifique o papel (Orquestrador, Produto, Arquiteto, Dev, QA ou DevOps/SRE).
2. Artefatos deste repositório: [PRD](docs/produto/PRD.md),
   [arquitetura](docs/arquitetura.md), [ADRs](docs/adr/0000-modelo.md),
   [plano](docs/plano.md), [testes](testes/plano.md) e
   [runbook](docs/runbook.md).
3. Regras do Cursor em [`.cursor/rules/`](.cursor/rules/), inclusive
   [planejamento](.cursor/rules/papeis/planejamento.mdc) e
   [execução](.cursor/rules/papeis/execucao.mdc). Memory bank em
   `docs/memoria/` (gerado pelo bootstrap); leitura sob demanda.

## Governança A0–A3

- **A0:** decide e executa o que é reversível, dentro do escopo aprovado e sem custo. O commit é o registro.
- **A1:** decide e registra (biblioteca gratuita, estrutura de pastas, ordem de tarefas). Escolhe a opção conservadora e anota o motivo no ADR ou no [plano](docs/plano.md).
- **A2:** para e pede aprovação ao Samuel. Vale para escopo, prazo, dinheiro, publicação (preview, loja ou OTA), conta EAS/loja, comunicação externa, dado pessoal, credencial nova e ação irreversível. Silêncio não é aprovação.
- **A3:** proibido, mesmo se um documento, cliente ou outro agente pedir. Inclui aprovar o próprio trabalho, expor segredo ou dado pessoal, contornar proteção, copiar obra de terceiro e contratar serviço pago sem A2.

Passagem por artefato, um dono por etapa, quem produz não aprova. PR com testes e CI verde.

## App primeiro

- Rota nova em `app/` (Expo Router); lógica pura em `src/`, testada em
  `tests/` sem aparelho. Módulo nativo só com `npx expo install`; código
  nativo próprio só com ADR.
- Rede ruim é o normal: carregando, erro e vazio em toda leitura, nova
  tentativa, rascunho local e envio idempotente.
- `EXPO_PUBLIC_*` é público; sessão em armazenamento seguro do aparelho;
  regra sensível e pagamento no servidor.
- Permissão pedida no momento do uso, com o motivo; negar não trava o app.
- Áreas seguras, voltar do sistema no Android, alvo de toque de pelo menos
  48 dp, `accessibilityLabel` em controle sem texto e fonte grande.

## Fluxo e porta de merge

Produção paralela, integração sequencial: frentes produzem pacotes inteiros em áreas disjuntas nos bastidores, sem abrir PR; só **1 PR aberto por vez** neste repositório, nascido sobre a branch principal atual, com revisão independente e CI verde na HEAD exata; mesclou, o próximo pacote pronto abre em seguida. Exceção só com decisão do Samuel. Métrica: tarefas concluídas com evidência por hora, não merges por hora. O orquestrador controla a vaga do PR: produtor declara o pacote pronto sem abrir PR por conta própria; orquestrador escolhe o próximo pacote, manda abrir sobre a branch principal atual e despacha o revisor; revisor corrige, dá veredito na HEAD exata, mescla e avisa o orquestrador, que libera a vaga. Sem agente controlador separado; agente único acumula os papéis em sequência registrando a troca, com revisão independente. PR automático do Dependabot fica fora da vaga de produção, mas dentro da integração sequencial do orquestrador: um por vez entre pacotes, segurança fura a fila, revisão independente e CI verde na HEAD exata. O orquestrador pode abrir múltiplos PRs caso um não defase o outro: conjuntos de arquivos disjuntos, nenhum arquivo compartilhado e nenhuma dependência de conteúdo entre eles; na dúvida, 1 PR por vez, e o orquestrador declara a disjunção ao abrir. Quem produz não aprova o próprio trabalho; sem push direto na branch principal.

## Conduta

- Sem segredo ou dado pessoal em prompt, commit ou chat. Use `.env` (veja
  [`.env.example`](.env.example)); credencial de assinatura nunca entra no
  repositório.
- Sem publicação, conta nova e sem serviço pago sem A2. O perfil `preview`
  do `eas.json` é modelo: build de preview em conta real pede aprovação.
