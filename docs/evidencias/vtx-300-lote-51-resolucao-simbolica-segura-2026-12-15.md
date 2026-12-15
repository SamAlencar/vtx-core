# VTX-300 — tratar ciclos de links simbólicos na resolução de referências (lote 51)

Data: 15/12/2026  
Base exata: `714b90e1cc86d97be2cc9aa17d03eec37a7a22d9`.

## Escopo

Incremento disjunto dos lotes 44–50. A validação de referências documentais agora captura falhas de resolução de caminhos (incluindo ciclos de links simbólicos) e registra diagnóstico por referência, em vez de interromper a execução do catálogo. A validação prossegue para referências posteriores.

## Arquivos

- `scripts/validar_catalogo.py`: captura `OSError`, `RuntimeError` e `ValueError` durante resolução e verificação de confinamento.
- `tests/test_vtx300_lote51.py`: fixture temporária com ciclo simbólico e arquivo válido posterior.
- Esta evidência: método, asserções e limites.

## Verificação

O teste dedicado cria dois links simbólicos em ciclo. Confirma um diagnóstico de referência não resolvível e confirma que a referência válida seguinte não é classificada como quebrada. Em plataformas sem suporte à criação de links simbólicos, o teste é marcado como skipped.

Execução local não realizada nesta sessão via API do GitHub. Exigir CI integral verde na HEAD exata do PR.

## Limites

- Sem alteração do catálogo YAML, matriz, documentos-fonte, INDEX, ROADMAP ou backlog.
- Fixture exclusivamente sintética; nenhum documento real de cliente é lido ou alterado.
- Não declara auditoria, maturidade ou aceite do conteúdo catalogado.
- Sem A2, custo, deploy, contas, credenciais, segredos, dados pessoais, permissões ou publicação operacional.
- VTX-300 permanece parcial; produtor não mescla e não usa auto-merge.

## Checklist

- [x] Branch criada diretamente da base exata informada.
- [x] Incremento disjunto dos lotes 44–50.
- [x] Implementação, teste dedicado e evidência.
- [ ] Teste local executado nesta sessão.
- [ ] CI integral verde na HEAD exata.
- [ ] Revisão independente na HEAD exata.
- [x] Produtor não mescla.
