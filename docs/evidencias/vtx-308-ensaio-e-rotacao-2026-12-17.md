# VTX-308 — ensaio sintético e runbook de rotação

Data: 2026-12-17. Base verificada: `main` em `a845300e16c862f4040010a4c510b34ca5482c26`.

## Entregue nesta parcial nomeada

- Harness executável em `tests/test_vtx308_ensaio_canal.py`: cria pedido e registro sintéticos em diretório temporário, executa o validador completo `validar_canal`, testa rejeição de e-mail não autorizado e de contexto/registro adulterados.
- Runbook em `knowledge/processos/rotacao-token-canal-decisoes.md`: rotação planejada, revogação emergencial, validação, critérios de interrupção e proibição de expor credenciais.
- Referência no INDEX, reconciliação do mestre/diário e registro de frequência.

## Reuso e limites

Declaração de reuso: foi reutilizado diretamente o validador canônico `scripts/validar_decisoes_canal.py`, o contrato e protocolo `knowledge/processos/canal-decisoes.md`, e os padrões de fixture/teste de `tests/test_canal_decisoes.py`. Não foi criada uma segunda implementação de autenticação, hash, autorização ou validação de schema.

O ensaio executável é offline e sintético. Ele demonstra o elo pedido → registro → validação no validador VTX-304 e os negativos locais. Não demonstra a função Cloudflare, verificação real de Access, emissão do token, API GitHub, cartão/UI, deploy, PR real ou revogação real.

## Bloqueios nomeados

- **VTX-305 — dono: Samuel:** criar token dedicado de escopo mínimo e guardá-lo como segredo na Cloudflare; concluir a função server-side que valida Access e abre PR. Nenhuma credencial foi criada ou solicitada.
- **VTX-306 — dono: Samuel:** aprovar o desenho final da concepção e concluir o cartão de decisão integrado à plataforma.

Após ambas as dependências, executar o E2E integrado com decisão sintética, e-mail não autorizado e payload adulterado através da função e do cartão, e então executar rotação/revogação somente em janela autorizada por Samuel. Até lá, VTX-308 permanece **aguardando**, parcial nomeada. Nenhuma A2 nova, produção, custo, publicação, segredo, dado real/pessoal ou mudança administrativa foi executada.
