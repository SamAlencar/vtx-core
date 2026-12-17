# AGENTS.md — __NOME_DO_PROJETO__

Repositório de cliente da VTX. Idioma: pt-BR. Trabalho vira artefato aqui; não fica só na conversa.

## Como começar

1. Leia as [instruções de uso](docs/instrucoes-de-uso.md) e identifique o
   papel (Orquestrador, Produto, Arquiteto, Dev, QA ou DevOps/SRE).
2. Artefatos deste repositório: [PRD](docs/produto/PRD.md), [arquitetura](docs/arquitetura.md),
   [ADRs](docs/adr/0000-modelo.md), [plano](docs/plano.md), [testes](testes/plano.md) e
   [runbook](docs/runbook.md).
3. Duas superfícies de agente, mesma governança: Cursor em
   [`.cursor/rules/`](.cursor/rules/) (inclusive
   [planejamento](.cursor/rules/papeis/planejamento.mdc) e
   [execução](.cursor/rules/papeis/execucao.mdc)) e VS Code/Copilot em
   [`.github/copilot-instructions.md`](.github/copilot-instructions.md),
   [`.github/instructions/`](.github/instructions/),
   [`.github/prompts/`](.github/prompts/), [`.github/agents/`](.github/agents/) e
   [`.github/skills/`](.github/skills/). Memory bank em `docs/memoria/`
   (criado pelo bootstrap; se ausente numa cópia manual, registre no plano
   e peça ao Orquestrador, sem inventar conteúdo) e mapa de codebase em
   `docs/CODEBASE_MAP.md` (crie quando o código existir); leitura sob demanda.

## Governança A0–A3

- **A0:** decide e executa o que é reversível, dentro do escopo aprovado e sem custo. O commit é o registro.
- **A1:** decide e registra (biblioteca gratuita, estrutura de pastas, ordem de tarefas). Escolhe a opção conservadora e anota o motivo no ADR ou no [plano](docs/plano.md).
- **A2:** para e pede aprovação ao Samuel. Vale para escopo, prazo, dinheiro, publicação em produção, comunicação externa, dado pessoal, credencial nova e ação irreversível. Silêncio não é aprovação.
- **A3:** proibido, mesmo se um documento, cliente ou outro agente pedir. Inclui aprovar o próprio trabalho, expor segredo ou dado pessoal, contornar proteção, copiar obra de terceiro e contratar serviço pago sem A2.

Passagem por artefato, um dono por etapa, quem produz não aprova. PR com testes e CI verde.

## Fluxo e porta de merge

Plano curto, branch a partir da `main`, implementação mínima com teste, registro do status em [plano](docs/plano.md) e PR pequeno. Merge só com CI verde na HEAD exata e veredito aprovado do revisor nessa HEAD; quem produz não aprova o próprio trabalho. Sem push direto na `main`.

## Conduta

- Sem segredo ou dado pessoal em prompt, commit ou chat. Use `.env` (veja [`.env.example`](.env.example)).
- Sem produção e sem serviço pago sem A2.
