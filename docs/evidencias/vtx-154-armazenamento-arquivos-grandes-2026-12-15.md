# Evidência VTX-154 — armazenamento de arquivos grandes

Data: 2026-12-15

## Escopo executado neste incremento

- Cálculo puro e determinístico do maior limiar de utilização atingido (70%, 85% ou 95%), sem arredondamento e sem dependência de provedor.
- Validação de entradas: inteiros, booleanos rejeitados, uso não negativo e cota positiva.
- Testes unitários sintéticos de fronteiras, progressão de severidade, excesso de cota e entradas inválidas.
- Documento arquitetural atualizado para separar a função implementada de telemetria, bloqueio de upload e integração ainda não implementados.
- Nenhuma alteração de template; não há arquivo novo de template a inventariar nesta entrega.
- Nenhuma conta, bucket, chave, serviço, plano ou recurso externo criado.

## Arquivos desta entrega

- `core/vtx_ifc/armazenamento.py`
- `tests/test_armazenamento_cotas.py`
- Atualização: `docs/operacao/armazenamento-arquivos-grandes.md`
- Atualização: `docs/evidencias/vtx-154-armazenamento-arquivos-grandes-2026-12-15.md`

O documento comparativo e o teste contratual do incremento anterior permanecem preservados.

## Verificações e limitações

A evidência executável será produzida pelo CI do PR: unittest/cobertura, Ruff, mypy, qualidade e ci-required. O produtor não executou checkout local nem alegou teste local; as escritas foram feitas exclusivamente pela API do GitHub. CI e revisão independente na HEAD exata são pendentes até o término desta rodada.

A função é um cálculo de política, não telemetria nem enforcement. Não comprova upload, TUS/multipart, deduplicação SHA-256, isolamento efetivo de projetos, backup, restauração, desempenho, custo real ou integração com provedor. VTX-154 permanece parcial/em andamento.
