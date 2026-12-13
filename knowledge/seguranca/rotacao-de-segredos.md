# Rotação e revogação de segredos

1. Gere o novo segredo na origem, sem expor o valor em chat ou commit.
2. Atualize `.env` local, Secrets do GitHub e Bitwarden, nessa ordem.
3. Rode o teste que usa o segredo e registre a evidência.
4. Revogue o antigo na origem e confirme que ele não autentica mais.
5. Registre no diário: o que rodou, quando e quem aprovou, sem o valor.

Vazamento suspeito: revogue primeiro, investigue depois. Rotação de produção é A2.
