# __NOME_DO_PROJETO__

Repositório de cliente da VTX, gerado por `scripts/bootstrap_projeto.sh`.

## Começar

1. Leia o [AGENTS.md](AGENTS.md).
2. Preencha o [PRD](docs/produto/PRD.md) e o [plano](docs/plano.md).
3. O CI em [`.github/workflows/ci.yml`](.github/workflows/ci.yml) roda lint, testes e build do exemplo `hello`.

## Estrutura

- `docs/produto/PRD.md` — requisitos (Produto)
- `docs/arquitetura.md` e `docs/adr/` — arquitetura e decisões (Arquiteto)
- `docs/plano.md` — plano do incremento (Orquestrador)
- `docs/instrucoes-template.md` — instruções complementares e contratos do template Python
- `testes/plano.md` — plano de testes (QA)
- `docs/runbook.md` — operação e rollback (DevOps/SRE)
- `src/hello.py` e `tests/test_hello.py` — exemplo inicial (substitua pelo código do projeto)
- `.env.example` — variáveis de ambiente; copie para `.env` e não commite o `.env`

## Perfil e contratos dos documentos

Ajuste `docs/perfil-projeto.yaml` ao tipo, risco e etapa reais. Os documentos de arquitetura, plano, runbook, suporte e instruções complementares carregam um bloco `vtx-contract` com responsável, evidência e gate. Quando um artefato não se aplicar, registre justificativa objetiva; documentos condicionais tornam-se obrigatórios conforme perfil. A validação dos perfis e dos casos de não aplicável é executada pelo pipeline do vtx-core.

## Hook de segredos

Instale uma vez: `pip install pre-commit && pre-commit install`. O hook roda [gitleaks](https://github.com/gitleaks/gitleaks) 8.30.1 antes de cada commit (`.pre-commit-config.yaml`). Não use `--no-verify`.

## Isolamento e segredos

Este é o repositório do cliente: código, dados e *GitHub Secrets* ficam aqui, não no vtx-core. Use `.env` local (veja `.env.example`) e nunca o commite. Política: no vtx-core, `knowledge/seguranca/isolamento-clientes.md`.
