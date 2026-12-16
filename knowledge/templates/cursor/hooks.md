# Hooks locais do Cursor (VTX-139)

O vtx-core versiona hooks mínimos em `.cursor/hooks.json`. O Cursor executa
os comandos a partir da raiz do projeto; os scripts usam a biblioteca padrão
do Python e formatadores que já estejam instalados.

## Eventos

| Evento | Política |
|---|---|
| `beforeShellExecution` | Nega `--no-verify`, push forçado, possíveis segredos literais e `rm -rf` fora da raiz Git. Remoção ambígua ou sem raiz Git identificável também é negada. |
| `beforeReadFile` | Nega `.env` e arquivos comuns de chave/credencial privada; permite exemplos nomeados (`.env.example`, `.env.sample`, `.env.template`, `.env.test.example`). |
| `afterFileEdit` | Executa `ruff format` em Python ou Prettier em extensões web/documentais, somente se o binário já estiver disponível. Não instala ferramentas. |

## Uso

Os hooks são ativados pelo Cursor ao abrir o repositório confiável. Requerem
Python 3 e, para formatação, Ruff/Prettier já presentes no ambiente. Não há
bootstrap, download, instalação ou configuração global. Para validar os
contratos sem abrir o editor:

```bash
python -m unittest tests.test_cursor_hooks
```

Os hooks recebem JSON pela entrada padrão. Os eventos de permissão respondem
com `{"permission":"allow"}` ou `{"permission":"deny"}`; a negação também
usa código de saída 2. Falha de entrada nos eventos de permissão é fechada.

## Limites

São guardrails locais de conveniência, não sandbox nem fronteira de segurança.
A análise shell é conservadora, baseada em texto/tokenização, e não interpreta
integralmente gramáticas de shell, aliases, funções, scripts externos ou
comandos codificados. Não substitui sandbox, permissões do sistema operacional,
revisão humana, proteção de branch ou verificações de segredo no CI. O hook de
leitura decide pelo caminho, sem varredura do conteúdo. O formatador não é
instalado nem executado quando indisponível.

Desenho adaptado e reescrito a partir do ECC, pin `90606c8` (MIT), sem copiar
scripts/regras literalmente. Confira o [guia oficial do Cursor](https://cursor.com/docs/agent/hooks)
antes de atualizar eventos ou protocolo.
