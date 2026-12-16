# VTX — Núcleo operacional de uma software house operada por agentes

A **VTX** desenvolve sistemas, aplicativos e plataformas com agentes de IA sob supervisão humana. Este repositório reúne o núcleo compartilhado: código de automação, definições de agentes, regras, base de conhecimento, templates e backlog.

**Visibilidade:** este repositório está público temporariamente desde 12/12/2026. Trate todo commit, issue, PR, nome de branch e artefato como informação pública. Não inclua segredos, credenciais, dados pessoais, conteúdo de clientes ou notas internas sensíveis. A mudança de visibilidade não altera a política de isolamento: código e dados operacionais de cada cliente ficam em repositório próprio.

## Começar

- **Humano:** leia [Instruções de uso](docs/instrucoes-de-uso.md).
- **Agente:** leia [AGENTS.md](AGENTS.md), identifique o papel em [agents/README.md](agents/README.md) e siga o cartão de partida.
- **Partida única:** execute `python3 scripts/partida.py` (Windows: `py -3 scripts/partida.py`); o comando valida o ambiente, chama o Doctor, instala o hook local `pre-push` sem sobrescrever hooks de terceiros e diz o próximo passo. Use `--check-only` para diagnóstico sem alterações.
- **Abertura do editor:** VS Code e Cursor executam a tarefa de partida ao abrir a pasta (pode ser necessário autorizar tarefas automáticas na primeira abertura).
- **Tarefa do backlog:** `python scripts/pacote_contexto.py VTX-123` (substitua pelo ID real).
- **Roteamento por intenção:** `python scripts/roteador_papel.py "descreva o pedido" --editor cursor` (ou `vscode`).
- **Novo repositório de cliente:** use `scripts/bootstrap_projeto.sh` e o conteúdo de `templates/projeto/`; não crie código de cliente em `projects/`.

A execução depende de Python 3.12+ e Git instalados. A partida não instala ferramentas do sistema, não cria credenciais, não altera configurações globais e não substitui revisão humana/independente. Se houver `core.hooksPath` ou hook `pre-push` de terceiros, o comando falha de forma explícita sem sobrescrevê-lo.

## Arquitetura e operação

| Componente | Local | Função |
|---|---|---|
| Núcleo VTX | este repositório | Agentes, automação, governança, conhecimento e backlog |
| Painel central | [repositório](https://github.com/SamAlencar/painel-central) · [site](https://samalencar.github.io/painel-central/) | Acompanhamento público com campos sanitizados |
| Gestão e documentos | Google Drive da conta VTX | Arquivos de gestão e relatórios; não é sincronizado integralmente para este repositório |
| Projetos-piloto | `projects/med-hub/` e `projects/plataforma-projetos/` | Ponteiros e documentação legada dos pilotos; não são diretórios para dados/segredos operacionais |

O painel central lê o backlog pela API do GitHub e atualiza o site por workflow do próprio repositório `painel-central` (a cada 30 minutos). O vtx-core não publica o site. Os campos expostos no painel são `id`, `titulo`, `fase`, `area`, `prioridade` e `status`; notas, responsáveis, caminhos e código não fazem parte da exportação.

O repositório `vtx-core` é público no momento; o texto de visibilidade deve ser atualizado se essa condição mudar. A plataforma privada `vtx-acompanhamento` ainda é separada e não substitui o painel central.

## Estrutura atual

A estrutura detalhada, a classificação entre operação e desenvolvimento do próprio repositório e a política de carga por diretório estão no [Mapa de classificação do repositório](docs/auditorias/mapa-classificacao-repositorio.md). O snapshot auditado na main de 14/12/2026 contém 881 arquivos versionados.

```text
AGENTS.md                 Entrada e regras gerais para agentes
agents/                   Papéis funcionais canônicos (selecionar um)
backlog/                  Backlog mestre, diários e decisões do próprio núcleo
core/                     Código compartilhado do núcleo
docs/                     Instruções e memória de engenharia do próprio repositório
knowledge/                Conhecimento operacional, descoberto por intenção
projects/                 Documentação/experimentos de projetos internos e pilotos
templates/                Modelos para gerar outros repositórios (não runtime de cliente)
scripts/                  Ferramentas de desenvolvimento/operação técnica do núcleo
tests/                    Testes do próprio vtx-core
.cursor/                  Regras e skills específicas do Cursor
.github/                  Adaptadores, instruções e automações do GitHub/Copilot
.vscode/                  Configuração do VS Code
.githooks/                Hook local do fluxo Git
registro/                 Registro de aprovações do próprio núcleo
```

Os diretórios `projects/med-hub` e `projects/plataforma-projetos` são documentação/ponteiros de pilotos; `projects/sandbox-*` contém experimentos internos. `templates/` é fonte para bootstrap e deve ser aberto somente quando o tipo de projeto for escolhido. `tests/`, `scripts/` e as configurações de editor/CI mantêm o próprio repositório; não são carregados integralmente como contexto operacional de cliente. Clientes e produtos não devem compartilhar credenciais, dados ou código operacional neste repositório.

## Qualidade e segurança

- O comando de partida instala o hook local de `pre-push`. Para o hook `pre-commit` do gitleaks, instale `pre-commit` (`pip install pre-commit`) e rode `pre-commit install`; são hooks distintos.
- O CI executa verificações de qualidade e testes em [`.github/workflows/testes.yml`](.github/workflows/testes.yml).
- `.env` e variantes são ignorados pelo Git; use [`.env.example`](.env.example) apenas como modelo sem valores reais.
- Nunca use `--no-verify` para contornar proteções.
- Ações de risco seguem [governança e aprovações](knowledge/processos/governanca-e-aprovacoes.md); merge segue a [porta para produção](knowledge/processos/porta-para-producao.md).

## Princípios

- Idioma de trabalho: português (pt-BR).
- Contexto mínimo: consulte [`knowledge/INDEX.md`](knowledge/INDEX.md) e carregue apenas os documentos relevantes.
- Uma tarefa por vez, com artefato, teste e evidência verificável.
- Quem produz não aprova a própria entrega.
- Sem custo adicional, serviço pago ou operação em produção sem aprovação aplicável.
- Toda mudança de trabalho deve ser registrada em `backlog/AAAA-MM-DD.yaml`, conforme [backlog/SCHEMA.md](backlog/SCHEMA.md).
