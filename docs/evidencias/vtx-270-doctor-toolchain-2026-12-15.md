# VTX-270 — Doctor de ambiente e toolchain

Data: 2026-12-15

Escopo: núcleo do Doctor; a extensão de artefatos do editor permanece na VTX-284.

## Comando

Na raiz do repositório:

    python scripts/doctor.py

O comando é somente leitura. Retorna código 0 e a mensagem "ambiente ok" quando a baseline está disponível; retorna código 1 com uma instrução por falha. Não instala nem atualiza ferramentas.

## Contrato verificado

| Superfície | Regra |
|---|---|
| Python | versão mínima 3.12 |
| uv | versão 0.10.0 |
| Node.js | major 24 |
| npm | major 11 (pin exato 11.21.1 é do packageManager dos templates) |
| Git | executável disponível e git --version funcional |
| Lint e análise | Ruff 0.17.7 e mypy 2.4.1 pelo ambiente lockado, sem sincronização automática |
| Cobertura | coverage 7.10.6 pelo ambiente lockado |
| Testes | módulo unittest do interpretador Python |
| Estrutura mínima | arquivos e diretórios de entrada do núcleo |
| Variáveis | atribuições ativas em .env.example são obrigatórias, inclusive com prefixo export; comentários são ignorados |

As versões correspondem à baseline documentada em knowledge/ferramentas/versoes-pinadas.md e aos pins de pyproject.toml. O Node/npm correspondem aos manifests dos templates mantidos pelo núcleo.

## Segurança e limites

- Somente nomes de variáveis ausentes podem aparecer na mensagem; valores nunca são lidos de .env nem impressos.
- O .env.example da raiz não declara variáveis ativas obrigatórias nesta baseline; os exemplos dos templates não são confundidos com configuração do próprio núcleo.
- `uv run --project RAIZ --locked --no-sync` não sincroniza nem instala dependências e usa o ambiente da raiz diagnosticada, não o diretório corrente.
- O Doctor não altera arquivos, permissões, configuração, serviços ou ambiente.
- Hooks, regras, prompts, agentes e MCP do editor continuam fora deste incremento e pertencem à VTX-284, no mesmo scripts/doctor.py.

## Testes

tests/test_doctor.py cobre baseline válida, versões incompatíveis, ferramentas ausentes, variáveis obrigatórias sem exposição de valores e arquivos-base ausentes. A execução local/CI deve ser registrada pelo pipeline; não se declara resultado antes de sua conclusão.
