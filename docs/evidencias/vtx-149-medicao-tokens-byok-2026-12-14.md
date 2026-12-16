# VTX-149 — medição de tokens, franquia e BYOK (14/12/2026)

## Incremento implementado

- Criado domínio provider-independent em templates/web-next/src/agentes/harness/medicao.ts: totalização de tokens, registro mínimo, reserva e finalização de franquia, pausa sem cobrança automática e gate Premium.
- Criado templates/web-next/src/agentes/harness/chaves-byok.ts: cifra/decifra AES-256-GCM com IV aleatório, tag de autenticação e AAD vinculada a usuário/projeto/provedor. Chave mestra é fornecida pelo ambiente do servidor; nenhuma chave real foi criada ou usada.
- Exportações adicionadas ao harness; inventário templates/INVENTARIO.json, knowledge/INDEX.md, roteamento.json e catálogo documental (curadoria pendente, sem inferir maturidade) reconciliados.
- Guia knowledge/engenharia/ia/medicao-tokens-byok.md descreve modelo de dados, fluxo, requisitos transacionais, segurança BYOK, exemplo e limites.
- Vitest em templates/web-next/tests/unit/medicao-byok.test.ts cobre contadores, registro sem prompt/resposta, reserva dentro/fora da franquia, saldo zerado, overflow, finalização, plano Premium, cifra/decifra, adulteração e contexto. Teste documental em tests/test_medicao_tokens_byok_doc.py verifica coerência entre guia, implementação e teste.

## Dependências e governança

- VTX-020 está concluída.
- VTX-148 está parcialmente entregue e integrada no PR #343; sua função de roteamento está disponível na main. O incremento usa essa capacidade conceitualmente, sem declarar concluídos streaming, provedor ou fallback.
- Sem A2 nova: respeitada a A2-2026-002 para a base técnica F13. Não foi criada conta, credencial, provedor, serviço externo, cobrança, chave real, dado de cliente ou publicação.
- A chave mestra é somente um contrato de ambiente; vault/KMS, rotação, armazenamento real, RLS, entitlement Premium do produto e adaptador de usage de provedor não foram integrados.
- As funções de franquia são puras. Concorrência entre execuções exige que o futuro repositório persista reserva/finalização em transação atômica; os testes não simulam banco/RLS.

## Validação

A validação local não foi executada neste ambiente. A suíte Vitest do template, typecheck/build, testes Python e verificador do inventário/ROADMAP devem ser confirmados pelo CI na HEAD final. Nenhum resultado de CI é antecipado por este registro.

VTX-149 permanece em andamento até CI integral verde e revisão independente na HEAD exata; integração operacional de usage, persistência transacional/RLS e gestão de segredo continuam como limites explícitos.
