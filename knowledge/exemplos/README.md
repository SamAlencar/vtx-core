# Golden paths anotados — exemplos por padrão (VTX-268)

> Engenharia · v1 · Revisado em 2026-12-16
> Resumo narrativo: [golden-paths.md](../engenharia/golden-paths.md).
> Cada exemplo abaixo é autocontido: um agente com pouco contexto lê
> **só o arquivo do padrão** e adapta, sem ler a base inteira.

## Os cinco padrões

| # | Padrão | Quando usar | Arquivo |
|---|---|---|---|
| 1 | Endpoint autorizado e RLS | Rota que lê/escreve dado de um dono ou inquilino | [01-endpoint-autorizado-rls.md](01-endpoint-autorizado-rls.md) |
| 2 | Formulário acessível | Entrada de dados por pessoa, com erro compreensível | [02-formulario-acessivel.md](02-formulario-acessivel.md) |
| 3 | Webhook idempotente e job com retry | Evento externo repetível e trabalho assíncrono | [03-webhook-idempotente-job-retry.md](03-webhook-idempotente-job-retry.md) |
| 4 | Migração e rollback | Mudança de esquema sem janela de indisponibilidade | [04-migracao-e-rollback.md](04-migracao-e-rollback.md) |
| 5 | Validação IFC | Conferir modelo IFC antes de aceitar ou publicar | [05-validacao-ifc.md](05-validacao-ifc.md) |

## Como adaptar (protocolo do agente com pouco contexto)

1. Escolha **um** padrão pela tabela; leia só esse arquivo.
2. Copie a estrutura de arquivos indicada e troque os nomes marcados
   como `exemplo`/`dono`/`recurso` pelos do projeto — nada além disso
   na primeira passagem.
3. Rode os testes do padrão antes de ligar qualquer integração real;
   dado sintético sempre, segredo nunca no código nem no teste.
4. Só depois abra o documento de referência citado no fim do padrão,
   se uma decisão não estiver coberta pelo exemplo.
5. Registre no PR qual padrão foi seguido e o que foi adaptado; desvio
   do padrão exige justificativa, não silêncio.

## Contrato comum dos exemplos

Todo exemplo tem as mesmas seções, nesta ordem: **Entrada**,
**Arquivos**, **Código mínimo**, **Testes**, **Comandos**,
**Erros comuns**, **Anti-padrões** e **Adaptação**. O teste de
contrato `tests/test_golden_paths_exemplos.py` confere as seções, os
links, os blocos Python compiláveis e os invariantes de cada padrão
(fail-closed, idempotência, acessibilidade, rollback ensaiado,
GlobalId/IDS). Exemplo que não passa no contrato não entra.

## Limites

São exemplos sintéticos de referência, não código de produção de um
cliente: autenticação real, provedor, fila, banco e ferramenta IFC do
projeto adotante substituem os dublês mantendo os invariantes. Nenhum
exemplo autoriza custo, conta, publicação ou dado pessoal.
