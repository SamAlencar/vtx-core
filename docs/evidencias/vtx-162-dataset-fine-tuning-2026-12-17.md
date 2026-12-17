# VTX-162 — dataset de fine-tuning: preparação (17/12/2026)

## Entrega

Pacote executável de preparação entregue inteiro em
`knowledge/engenharia/ia/dataset-fine-tuning.md`, com validador fail-closed
em `scripts/validar_dataset_fine_tuning.py`, sem A2, custo, publicação,
captura de dado real, consentimento presumido ou fine-tuning. A VTX-162
segue **parcial nomeada (não concluída)**, status `aguardando` no mestre e
no diário: nenhum registro real foi capturado.

## Aceite versus evidência

| Critério do mestre | Evidência |
|---|---|
| Registrar pares pedido → ação no IFC | §2 esquema versão 1 do registro: pedido anonimizado, contexto IFC com referência pseudonimizada, ação como função de domínio versionada, resultado decidido pelo projetista e metadados mínimos |
| Consentimento explícito | §3 opt-in separado e específico para fine-tuning, sem consentimento presumido, escopo declarado e vínculo com a pessoa fora do dataset |
| Anonimização | §4 remoção e pseudonimização antes de o registro existir, varredura automática e revisão humana amostral |
| Opção de sair | §5 opt-out no mesmo canal, apagamento do dataset e de treinos seguintes, limite honesto sobre modelo já treinado |
| Retenção e exclusão | §6 teto de 24 meses, dado bruto não retido, backup na mesma regra e expurgo verificável |
| Qualidade, curadoria e vieses | §7 rótulo pela evidência, deduplicação, separação treino/validação sem vazamento e vieses conhecidos com mitigação |
| Exemplo sintético e validador | §8 exemplo sintético validável e §9 validador fail-closed; teste de contrato extrai o exemplo do documento e recusa mutações sem consentimento, com identificador pessoal e fora do esquema |

Contrato automatizado: `tests/test_vtx162_dataset_fine_tuning.py` (estado
não ativado, aceite, fronteiras VTX-146/150/160/161, links, validador,
catálogo/roteamento/INDEX, backlog com uma entrada no diário de 2026-12-17
e esta evidência).

## Catálogo, roteamento e índice

- `knowledge/catalogo.yaml`: +1 registro `experimental`, desenvolvimento,
  sob demanda (143 registros, 132 completos, 11 pendentes, 0 sem registro);
  contagens históricas dos testes do catálogo atualizadas no mesmo pacote.
- `knowledge/roteamento.json`: exclusão justificada em `fora_roteamento`
  (captura em preparação, aguardando lançamento e decisão do Samuel;
  roteamento próprio nasce na ativação).
- `knowledge/INDEX.md`: linha de intenção e documento 125 (parcial).
- ROADMAP: status, título e entregável inalterados, sem diff esperado;
  paridade do gerador (`scripts/gerar_roadmap.py`) a conferir na revisão.

## Restante nomeado (parcial)

- Samuel: lançamento/validação comercial (tarefa adiada até 3 clientes
  pagantes; antecipar é decisão registrada dele), decisão de ativar a
  captura e provedor/custo de treino, se houver.
- Advogado: redação final do consentimento e da política, alinhada às
  minutas preliminares da VTX-160; encarregado de dados pela VTX-083.
- Produto: captura ligada só após opt-in, anonimizador na origem, vínculo
  pessoa ↔ registros fora do dataset, opt-out, expurgo e acesso restrito.
- Qualidade: primeiro lote real validado, distribuição por
  disciplina/função registrada e modelo resultante aprovado na suíte de
  evals da VTX-163 antes de qualquer uso.

## Declaração de reuso

- `backlog/projeto.yaml` (VTX-162) — aceite, dependências VTX-150/VTX-146,
  adiamento até 3 clientes pagantes e entregável.
- `knowledge/conformidade/ia-privacidade.md` (VTX-150) — classes de dado,
  minimização, redação sem vazar valor e checklist de provedor, reusados
  como fronteira entre provedor que não treina e dataset próprio.
- `knowledge/engenharia/ia/funcoes-de-dominio.md` (VTX-146) — ação como
  função nomeada com versão do esquema e parâmetros JSON.
- `knowledge/engenharia/ia/evals.md` (VTX-163) — régua de regressão para
  modelo resultante de fine-tuning.
- `knowledge/processos/programa-alpha.md` (VTX-161) — fronteira de
  consentimento separado entre alpha e captura para treino.
- `registro/frequencia-acesso/README.md` — registro de frequência do
  produtor em `registro/frequencia-acesso/2026-12.jsonl`.

## Limites

Preparação documental com exemplo sintético e validador: não prova
anonimização perfeita de texto livre, demanda, qualidade de modelo futuro
nem conformidade jurídica. Produtor não mescla nem revisa o próprio PR;
revisão independente confere CI e veredito na HEAD final exata.
