# Contrato de manifestos de conexões

> VTX-115 · F11 · v1 · Somente metadados declarativos; não configura nem executa conexões.

## Arquivos canônicos

- Schema: [CONEXOES.schema.json](CONEXOES.schema.json).
- Manifesto do núcleo: [vtx-core/conexoes.yaml](vtx-core/conexoes.yaml).
- Ponteiro do piloto: [plataforma-projetos/conexoes.yaml](plataforma-projetos/conexoes.yaml).
- O repositório privado do piloto mantém a cópia operacional declarativa em sua raiz: `conexoes.yaml`.

## Estrutura

Cada manifesto contém `schema_version: 1`, `projeto_id` estável e uma lista `conexoes`. Cada item declara:

- `id`: identificador local único no projeto;
- `ferramenta_id`: ID existente em `knowledge/ferramentas/recursos.yaml` (catálogo F12);
- `tipo`: `api`, `mcp`, `webhook`, `oauth`, `storage` ou `database`;
- `ambiente`: `dev`, `staging` ou `producao`;
- `status`: `planejada`, `ativa` ou `desativada`;
- `segredo_ref` (opcional): referência opaca, nunca o valor do segredo;
- `escopos` (opcional): lista de escopos mínimos declarados.

## Segurança e limites

1. Nunca registrar token, senha, chave, cookie, DSN, conteúdo de `.env` ou dado pessoal. O schema rejeita propriedades extras, inclusive campos como `token`, `api_key` e `password`.
2. Quando necessário, `segredo_ref` usa apenas o formato `env:NOME_DA_VARIAVEL`, `github_secret:NOME_DO_SECRET` ou `vault:CAMINHO_OPACO`. O texto é um identificador, não uma credencial. A resolução da referência fica fora deste contrato.
3. `ferramenta_id` deve existir no catálogo F12. O manifesto não instala, habilita, autentica, testa disponibilidade nem chama ferramentas.
4. Não declarar conexão como ativa sem implementação e autorização aplicáveis. A lista inicial fica vazia; MCP permanece vazio conforme decisão vigente.
5. Nenhum deploy, conta, token, serviço pago, permissão ou chamada externa é criado por esta entrega. Produção, dados reais e mudanças de acesso continuam sujeitos aos portões próprios e A2 quando aplicável.

## Validação

Executar `python scripts/validar_conexoes.py`. O CI chama o mesmo validador no job `qualidade`; os testes cobrem schema, IDs do catálogo, unicidade e rejeição de valores de segredo. O repositório do projeto replica apenas o manifesto vazio e referencia este contrato; a validação central não depende de clonar repositório privado.

A entrega não inclui exemplos de conexão preenchidos: os dois manifestos permanecem vazios, inclusive para MCP. Uma futura inclusão deverá selecionar um ID real do catálogo, justificar escopos mínimos e passar pela revisão e pelos portões de autorização próprios.


## VTX-116 — consulta somente leitura

Executar `python scripts/verificar_status_conexoes.py` para listar os metadados
declarados nos dois manifestos e contar os estados `planejada`, `ativa` e
`desativada`. O relatório não imprime `segredo_ref` nem qualquer valor de
credencial. Manifesto vazio é reportado explicitamente.

O termo **status** é estritamente declarativo: `ativa` não comprova
conectividade, autenticação, disponibilidade ou saúde do serviço. O verificador
não resolve referências de segredo, não lê variáveis de ambiente, não chama
serviços, não escreve arquivos e não gera JSON. Erros de validação são
resumidos sem ecoar valores do manifesto.
