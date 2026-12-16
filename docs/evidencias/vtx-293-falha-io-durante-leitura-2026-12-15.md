# VTX-293 — falha de I/O após início da leitura

## Escopo

Décimo nono incremento técnico, restrito à regressão do comportamento fail-closed quando a leitura do JSONL falha depois que um registro válido já foi lido. Não altera o parser, o contrato JSON Schema nem o procedimento operacional fora do registro desta cobertura.

## Cobertura adicionada

- Injeta falha sintética e determinística na segunda chamada a readline, após a primeira linha válida.
- Confirma que a API retorna contagem zero, descartando o resultado parcial da leitura.
- Exercita também a interface CLI e confirma código de saída de falha.
- Verifica que o diagnóstico permanece genérico e não reproduz a mensagem interna da exceção nem o caminho do arquivo.
- A falha é simulada por fluxo em memória; nenhum arquivo de log real é consultado.

## Verificação e limites

- Teste sintético adicionado; execução local não realizada nesta sessão via API.
- Exigir CI integral verde e revisão independente na HEAD exata.
- Sem alteração de produção, JSON Schema, coleta, integração, retenção, permissões, A2, custo, deploy ou publicação.
- Sem logs reais, fontes externas, contas, credenciais, segredos ou dados pessoais.
- VTX-293 permanece parcial; ROADMAP não editado manualmente.

**Produtor não mescla.**
