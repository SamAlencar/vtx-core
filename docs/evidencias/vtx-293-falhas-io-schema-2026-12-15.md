# VTX-293 — falhas de leitura e carregamento do schema

## Escopo

Décimo oitavo incremento técnico, restrito ao comportamento fail-closed do validador local de eventos JSONL previamente sanitizados quando não consegue abrir/ler a entrada ou carregar/validar o schema.

## Cobertura adicionada

- Simula falha de leitura usando um caminho que é diretório, sem depender de permissões específicas do sistema operacional.
- Confirma retorno sem eventos aceitos e diagnóstico genérico.
- Exercita a interface CLI e confirma que o caminho interno não aparece na saída.
- Fornece um schema JSON sintaticamente válido, mas inválido segundo Draft 2020-12, e confirma falha genérica sem exposição do caminho.
- Atualiza o procedimento para explicitar que falhas de I/O e do schema não expõem caminho nem conteúdo.

## Verificação e limites

- Testes sintéticos adicionados; execução local não realizada nesta sessão via API.
- Exigir CI integral verde e revisão independente na HEAD exata.
- Sem leitura de logs reais, fontes externas, contas, credenciais, segredos ou dados pessoais.
- Sem alteração do JSON Schema aprovado, coleta, integração, retenção, permissões, A2, custo, deploy ou publicação.
- VTX-293 permanece parcial; ROADMAP não editado manualmente.

**Produtor não mescla.**
