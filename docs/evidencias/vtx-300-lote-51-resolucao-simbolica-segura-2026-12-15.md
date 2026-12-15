# VTX-300 — tratar ciclos de links simbólicos na resolução de referências (lote 51)

Data: 15/12/2026  
Base sincronizada: `f4b66a310b80dfc9fef492b8e3bfb723a36e423d`.

## Escopo

Incremento disjunto dos lotes 44–50. A validação de referências documentais agora captura falhas de resolução de caminhos (incluindo ciclos de links simbólicos) e registra diagnóstico por referência, em vez de interromper a execução do catálogo. A validação prossegue para referências posteriores. A distinção entre caminhos não resolvíveis e caminhos resolvidos fora do repositório preserva o contrato de diagnóstico anterior.

## Arquivos

- `scripts/validar_catalogo.py`: captura `OSError` e `RuntimeError` durante resolução e mantém `ValueError` de confinamento como referência fora do repositório.
- `tests/test_vtx300_lote51.py`: fixture temporária com ciclo simbólico e arquivo válido posterior.
- Esta evidência: método, asserções e limites.

## Verificação

O teste dedicado cria dois links simbólicos em ciclo. Confirma um diagnóstico de referência não resolvível e confirma que a referência válida seguinte não é classificada como quebrada. Em plataformas sem suporte à criação de links simbólicos, o teste é marcado como skipped. Os testes legados dos lotes 48 e coringa também verificam a mensagem específica para referências externas.

Execução local não realizada nesta sessão via API do GitHub. Exigir CI integral verde na HEAD exata do PR.

## Sincronização

A branch foi sincronizada com a main em `f4b66a310b80dfc9fef492b8e3bfb723a36e423d`, preservando o incremento do lote 51.

## Limites

- Sem alteração do catálogo YAML, matriz, documentos-fonte, INDEX, ROADMAP ou backlog.
- Fixture exclusivamente sintética; nenhum documento real de cliente é lido ou alterado.
- Não declara auditoria, maturidade ou aceite do conteúdo catalogado.
- Sem A2, custo, deploy, contas, credenciais, segredos, dados pessoais, permissões ou publicação operacional.
- VTX-300 permanece parcial; produtor não mescla e não usa auto-merge.

## Checklist

- [x] Incremento disjunto dos lotes 44–50.
- [x] Implementação, teste dedicado e evidência.
- [x] Sincronização com a main informada.
- [ ] Teste local executado nesta sessão.
- [ ] CI integral verde na HEAD exata.
- [ ] Revisão independente na HEAD exata.
- [x] Produtor não mescla.
