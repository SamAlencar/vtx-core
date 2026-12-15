# VTX-300 — Parte 3/3: curadoria final e decisão de metadados

Data: 15/12/2026  
Base auditada: `20ae2a951e0a087d0a8fc6a82dd3cf1ae0f83092` (main após o merge do PR #460).

## Objetivo e regra de decisão

Concluir a curadoria dos 104 registros que a Parte 2 reconciliou como pendentes. A decisão de preencher maturidade, proprietário, data e intervalo de revisão exige evidência documental explícita e suficiente para o próprio documento. Proveniência, autoria de decisão, nome de papel/agente, estado de adoção de ferramenta, data de commit, data de consulta, presença de testes ou descrição normativa não substituem: (a) responsável formal pelo documento; (b) avaliação e aceite explícitos de maturidade; (c) revisão formal datada; e (d) intervalo de revisão sustentado pelo processo aplicável.

A curadoria não transforma ausência de prova em valor padrão. Campos sem suporte permanecem ausentes e o registro continua com `curadoria: pendente`. Não houve alteração de `knowledge/catalogo.yaml`.

## Cobertura individual reconciliada

A matriz `docs/evidencias/vtx-300-lote-36-matriz-cobertura-curadoria-2026-12-15.csv` foi usada como índice canônico dos 104 caminhos pendentes, sem criar uma segunda lista suscetível a divergência. A Parte 2 comprovou igualdade exata entre matriz e catálogo, unicidade, existência de cada documento e relatório e distribuição:

| Grupo | Registros | Decisão de curadoria |
|---|---:|---|
| Auditorias individuais anteriores, lotes 25–35 | 97 | Reexaminadas por documento e relatório referenciado; nenhum reúne a evidência conjunta exigida |
| Registro novo auditado no lote 36 (`knowledge/seguranca/rotacao-de-segredos.md`) | 1 | Procedimento e proveniência presentes; sem responsável formal, execução observada, revogação/teste comprovados ou revisão datada |
| Exclusões explícitas de escopo | 6 | Não são candidatas à promoção nesta tarefa |
| **Total reconciliado** | **104** | **0 promoções; 104 permanecem pendentes** |

Os relatórios dos lotes 25–35 registram a verificação individual, a lacuna específica que impede promoção e resultado zero promovidos em cada lote. As lacunas recorrentes são ausência de proprietário documental e de aceite/revisão datados; conforme o documento, também faltam evidência de execução/adoção sustentada, medição, teste operacional, revalidação de dados mutáveis, aprovação de proposta ou confirmação de eficácia. O lote 36 examina separadamente o único registro novo e mantém a mesma conclusão. A referência de proveniência de versões pinadas foi retificada no lote 37; isso corrige origem, não supre os metadados de curadoria.

### Exclusões preservadas

- `knowledge/engenharia/bim/versionamento-ifc.md` — F13/IFC.
- `knowledge/engenharia/ia/funcoes-de-dominio.md` — F13/IFC.
- `knowledge/tecnologia/competencias-especializadas.md` — competências especializadas F13.
- `knowledge/ferramentas/avaliacoes/graphify.md` — piloto Graphify.
- `knowledge/ferramentas/piloto-trail-code.md` — piloto Trail-Code.
- `knowledge/projetos-internos/plataforma-acompanhamento.md` — F11.

As exclusões não contam como curadoria concluída nem como promoção. VTX-010 permanece parcial e fora do escopo.

## Resultado final da Parte 3/3

- Catálogo: **110 registros**, **104 pendentes**, **6 completos**, **0 sem registro**.
- Cobertura da matriz: **104/104**, sem duplicidades.
- Auditorias anteriores verificadas: **97**; novo registro avaliado no lote 36: **1**; exclusões explícitas: **6**.
- Registros promovidos nesta parte: **0**.
- Metadados de maturidade, proprietário, data ou intervalo inventados/preenchidos por inferência: **0**.
- Alterações no catálogo e nos documentos-fonte: **nenhuma**.

A Parte 3 conclui a decisão de curadoria para a cobertura elegível existente: os 104 casos foram avaliados e todos permanecem pendentes por falta de evidência documental conjunta suficiente. A VTX-300 mestre continua **em andamento/parcial**; o bloqueio residual é objetivo: cada documento precisa receber, por processo autorizado, responsável formal, aceite explícito de maturidade e registro de revisão datada/intervalo antes de qualquer promoção. Esta entrega não declara maturidade global nem encerra artificialmente a VTX-300.

## Testes e limites

Novo contrato: `tests/test_vtx300_parte3_curadoria.py`. Ele fixa contagens e distribuição da matriz, compara exatamente seus caminhos aos 104 pendentes, verifica a existência das fontes e relatórios, confirma as seis exclusões, exige o resultado sem promoção nos relatórios individuais e protege os campos proibidos em registros pendentes. Os testes das Partes 1 e 2 permanecem como regressão integrada.

Sem A2, custo, contas, credenciais, segredos, dados pessoais, permissões, deploy, publicação ou acesso externo. Nenhum conteúdo-fonte foi reescrito. ROADMAP não editado manualmente; geração permanece exclusiva de `scripts/gerar_roadmap.py`. VTX-010 não foi alterada nem concluída. Produtor não mescla.

Validação local não executada nesta sessão via API; exigir suíte integral, lint e CI verde na HEAD final exata, além de revisão independente.
