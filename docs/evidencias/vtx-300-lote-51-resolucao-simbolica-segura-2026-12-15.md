# VTX-300 — tratar ciclos de links simbólicos na resolução de referências (lote 51)

Data: 15/12/2026  
Base sincronizada: `72c1e86cacc6ae9591d2fb85b7a39a0dbed1e1fe` (merge da main na branch: `d4650eeacc0d17f1a7893f00d868c383656beb01`).

## Escopo

Incremento disjunto dos lotes 44–50. A validação de referências documentais captura falhas de resolução de caminhos (incluindo ciclos de links simbólicos) e registra diagnóstico por referência, em vez de interromper a execução do catálogo. A validação prossegue para referências posteriores. A distinção entre caminhos não resolvíveis e caminhos resolvidos fora do repositório preserva o contrato de diagnóstico anterior.

## Arquivos

- `scripts/validar_catalogo.py`: captura `OSError`, `RuntimeError` e `ValueError` durante `Path.resolve()` (incluindo caminhos com NUL); mantém `ValueError` de confinamento como referência fora do repositório.
- `tests/test_vtx300_lote51.py`: fixture temporária com ciclo simbólico e arquivo válido posterior.
- Esta evidência: método, asserções, diagnóstico do CI, correção e limites.

## Diagnóstico do CI e correção

Na execução do workflow `testes` (run `49623682205`), job `unittest` (job `152825563506`), na HEAD `581707ff9cfaab5218f8dc404645967aac8975a2`, foram executados 804 testes: 2 falharam e 2 foram skipped. As falhas eram:

- `tests/test_catalogo_coringa.py::test_referencia_fora_do_repositorio_e_recusada`: esperava o diagnóstico legado `referência fora do repositório`.
- `tests/test_vtx300_lote48.py::test_referencia_simbolica_externa_e_rejeitada_e_interna_e_aceita`: esperava a mesma distinção para link simbólico externo.

Causa: o bloco de exceção tratava `ValueError` de `relative_to()` como falha genérica de resolução. A correção separa as operações: a exceção `OSError`/`RuntimeError` de `resolve()` gera `referência inválida ou não resolvível`; o `ValueError` de `relative_to()` gera `referência fora do repositório`. O teste dedicado do ciclo simbólico passou na execução anterior.

A correção foi registrada na branch do PR. O CI precisa ser reexecutado e confirmado verde na HEAD final exata; não se declara sucesso antes dessa confirmação.

## Verificação

Dois testes dedicados e independentes cobrem os casos. Um cria dois links simbólicos em ciclo, confirma o diagnóstico de referência não resolvível e que a referência válida seguinte não é classificada como quebrada; em plataformas sem suporte a links simbólicos, somente esse teste é marcado como skipped. O outro cobre caminho com NUL e a continuidade para referência válida posterior, sem depender de links simbólicos. Os testes legados dos lotes 48 e coringa protegem o diagnóstico específico para referências externas.

Execução local não realizada nesta sessão via API do GitHub. Exigir CI integral verde na HEAD exata do PR.

## Sincronização

A branch foi sincronizada com a main em `72c1e86cacc6ae9591d2fb85b7a39a0dbed1e1fe` pelo merge `d4650eeacc0d17f1a7893f00d868c383656beb01`, preservando o incremento do lote 51.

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
- [x] Causa das duas falhas do CI identificada e correção registrada na branch.
- [ ] Testes locais executados nesta sessão.
- [ ] CI integral verde na HEAD final exata.
- [ ] Revisão independente na HEAD final exata.
- [x] Produtor não mescla.
