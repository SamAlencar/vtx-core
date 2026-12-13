# Cofre de segredos para agentes

Decisão A2-2026-12-12-segredos: `.env` local fora do Git para desenvolvimento, GitHub Secrets e Environments para CI e deploy, Bitwarden como cofre quando o `.env` não bastar. 1Password descartado por custo.

## Regras

- `.env` nunca versionado; `.env.example` só com nomes de variáveis.
- Chave por projeto e por ambiente; desenvolvimento nunca usa chave de produção.
- Conta de serviço em vez de conta pessoal.
- Agente usa o segredo pelo ambiente, sem imprimir, copiar ou registrar o valor.
- Segredo de produção ou dado de cliente: Secrets do Actions ou Bitwarden, nunca `.env` solto.
