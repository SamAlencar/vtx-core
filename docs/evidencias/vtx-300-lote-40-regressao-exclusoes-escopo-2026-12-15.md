# VTX-300 — regressão do conjunto de exclusões de escopo (lote 40)

Data: 15/12/2026  
Base do PR: `ddff050954fe3bd9446893fdc40582b246895a21` (main sincronizada no momento da revisão).

## Escopo

Incremento repetitivo e disjunto dos lotes 36–39: tornar explícito em teste o conjunto de seis registros que a reconciliação classificou como exclusões de escopo. O teste cruza a matriz de cobertura com o catálogo atual e protege contra inclusão acidental desses itens na fila geral ou promoção de curadoria sem revisão própria.

## Conjunto verificado

- `knowledge/engenharia/bim/versionamento-ifc.md` — frente F13/IFC.
- `knowledge/engenharia/ia/funcoes-de-dominio.md` — funções especializadas F13.
- `knowledge/ferramentas/avaliacoes/graphify.md` — piloto Graphify.
- `knowledge/ferramentas/piloto-trail-code.md` — piloto Trail-Code.
- `knowledge/projetos-internos/plataforma-acompanhamento.md` — frente F11.
- `knowledge/tecnologia/competencias-especializadas.md` — competências especializadas F13.

## Verificações automatizadas

- A matriz contém exatamente os seis caminhos acima com status `exclusao_escopo`.
- Cada registro continua no catálogo com `curadoria: pendente`.
- A justificativa e a referência documental permanecem presentes e apontam para a evidência da reconciliação do lote 36.
- Nenhum dos seis itens é reinterpretado como candidato da fila geral.

## Checklist e limites

- [x] Branch criada da main atual.
- [x] Teste contratual dedicado em `tests/test_vtx300_lote40.py`.
- [x] Apenas leitura de YAML/CSV e arquivos locais; sem rede, serviços, contas ou credenciais.
- [x] Nenhum documento-fonte, metadado do catálogo, matriz ou ROADMAP alterado.
- [x] Exclusões F13/IFC, pilotos Graphify/Trail-Code e F11 preservadas; VTX-010 fora do escopo.
- [x] CI integral 18/18 verde na HEAD original `b16f3fc680983de1a58058f56c50d6fa91e070c2`.
- [ ] Após a correção documental desta revisão, aguardar CI integral verde e revisão independente na nova HEAD exata.

Este contrato protege o limite de escopo; não constitui auditoria de conteúdo nem evidência de maturidade. Nenhum registro é promovido. VTX-300 permanece parcial.

Sem A2, custo, contas, credenciais, segredos, dados pessoais, permissões, deploy ou publicação. ROADMAP não foi editado; nenhuma mudança de backlog/status executável foi feita, portanto o gerador oficial não precisou ser invocado.

Produtor não mescla.
