# Roteador de papel por intenção

O roteador recebe um pedido em linguagem natural e devolve o papel, o prompt
canônico e os documentos de contexto que devem ser carregados. A busca usa o
registro [roteamento.json](../roteamento.json), não uma segunda tabela de
palavras-chave.

## Uso

```bash
python scripts/roteador_papel.py \
  "implementar endpoints REST e contrato OpenAPI" --editor cursor
python scripts/roteador_papel.py "revisar PR e aprovar bloqueios" --editor vscode
python scripts/roteador_papel.py \
  "criar roteador de papel por intenção" --editor vscode --tarefa VTX-278
```

O comando é somente leitura. Não inicia agentes, abre o editor, cria PRs,
instala recursos ou executa ações externas.

A entrada é fail-closed: o pedido é uma linha curta (até 2.000 caracteres,
sem caractere de controle ou invisível) e **não é ecoado** na saída — só o
tamanho sai em `pedido_caracteres`, porque um segredo colado por engano no
pedido não pode voltar para log ou transcrição. `--tarefa` só aceita o
formato `VTX-NNN`; tarefa inexistente ou pacote recusado viram erro
estruturado (código 2 no CLI, sem traceback e sem ecoar a entrada).

## Como decide

1. Pontua o pedido contra gatilhos e palavras-chave do registro de roteamento.
2. Escolhe o documento com maior pontuação; exibe até três correspondências.
3. Usa o campo `papel` para selecionar `agents/<papel>.md` e o campo
   `prompt` para selecionar `.github/prompts/<prompt>.prompt.md`.
4. Monta um pacote enxuto com instruções gerais, agente, prompt, documento
   principal e documentos relacionados.
5. Acrescenta as instruções do Cursor ou do VS Code conforme o editor informado.
6. Com `--tarefa ID`, chama o gerador existente
   `scripts/pacote_contexto.py` para acrescentar aceite, dependências e
   verificação daquela tarefa.

| Pedido | Papel | Prompt |
|---|---|---|
| nova funcionalidade, escopo, PRD | produto | executar-tarefa |
| desenho técnico, stack, integração | arquiteto | executar-tarefa |
| API, banco, regra de negócio | dev-backend | executar-tarefa |
| tela, app, experiência | dev-frontend-mobile | executar-tarefa |
| revisar PR, aprovar, bloquear | revisor | revisar-pr |
| testar, reproduzir defeito | qa | executar-tarefa |
| CI, deploy, incidente | devops-sre | executar-tarefa |
| biblioteca ou repositório externo | arquiteto | buscar-repositorio |
| auditoria do repositório e segurança | especialistas | auditar-repositorio |
| dúvida de fila ou prioridade | orquestrador | executar-tarefa |

O validador confirma que todo papel e prompt apontado existe. A busca é lexical
e determinística: não é um classificador semântico. Se não houver pontuação
positiva, o retorno é explicitamente um fallback para o orquestrador; não
inventa confiança nem atribui uma especialidade.

## Contexto por editor

- **Cursor:** inclui as regras de papel e stack em `.cursor/rules/` e a regra
  de economia de contexto.
- **VS Code:** inclui as instruções correspondentes em
  `.github/instructions/`.
- O prompt canônico continua em `.github/prompts/`; o roteador o aponta como
  conteúdo de referência, sem afirmar que o Cursor o carrega automaticamente.

## Verificação e limite do piloto

Os testes usam pedidos representativos dos dois ambientes e verificam papel,
prompt e arquivos de contexto resultantes. Isso valida o roteador de forma
automatizada, mas não substitui uma sessão real em cada editor. A execução
interativa no Cursor e no VS Code permanece no piloto da VTX-279.
