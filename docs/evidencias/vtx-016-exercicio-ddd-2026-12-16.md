# VTX-016 — Exercício sintético de padrões de projeto e DDD (2026-12-16)

## Objetivo e escopo

Este registro aplica o guia knowledge/engenharia/padroes-de-projeto-ddd.md a um caso fictício de SaaS de suporte técnico. Não representa cliente, equipe, dado ou operação real. O objetivo é conferir consistência entre vocabulário, fronteiras, modelo tático, padrões e exemplo de código.

## Aplicação do método

1. **Subdomínios:** Atendimento (núcleo), Organização (suporte) e Notificações (genérico).
2. **Contextos:** Atendimento controla ciclo de vida e atribuição; Organização mantém equipes; Notificações traduz o contrato interno para provedor externo.
3. **Linguagem:** Solicitação, Equipe, PrazoResposta e Atribuição têm significados explícitos; sinônimos não são intercambiados.
4. **Agregado:** Solicitação é a raiz; só aceita atribuição quando está aberta. Equipe é referenciada por ID, sem carregar outro agregado.
5. **Objeto de valor:** PrazoResposta é imutável e rejeita duração não positiva.
6. **Evento:** SolicitaçãoAtribuida é fato ocorrido e segue para publicação fora do domínio.
7. **Integração:** persistência do agregado e Outbox compartilham transação local; consumidor tolera entrega repetida. Notificações usa Adapter.
8. **Variação:** Strategy só é introduzida se a política de prazo variar por plano; para regra única, mantém-se implementação direta.

## Teste de consistência

O teste automatizado tests/test_padroes_projeto_ddd.py verifica:
- presença das seções e indexação do guia;
- existência das invariantes no exemplo (prazo positivo e atribuição somente no estado aberto);
- coerência dos elementos citados (ID de equipe, evento, repositório, Outbox, Adapter e Strategy);
- correspondência entre exercício e vocabulário/técnicas documentadas;
- unicidade do registro VTX-016 e alinhamento do entregável/status no mestre.

**Não executado localmente:** esta execução não dispõe de clone, shell ou execução dos testes/gerador. O teste será executado pela CI do PR; o resultado será registrado após leitura dos checks e logs. Nenhum resultado local é alegado.

## Critério de aceite e limites

- [x] Guia aplicável à VTX com decisões de quando usar e quando evitar.
- [x] Exemplo sintético com agregado, objeto de valor, evento, fronteira e padrões.
- [x] Teste automatizado de consistência adicionado; execução aguardando CI.
- [x] Evidência sintética documentada; não é prova de uso em cliente real.
- [ ] CI verde na HEAD final exata e revisão independente.
- [ ] ROADMAP validado/regenerado exclusivamente pelo gerador oficial na CI; não foi editado manualmente.

Sem merge, A2, custo, publicação, segredo ou dado pessoal.
