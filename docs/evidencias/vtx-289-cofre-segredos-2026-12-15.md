# VTX-289 — evidência e reconciliação do cofre de segredos

Data: 15/12/2026

## Escopo e base

- Repositório: `SamAlencar/vtx-core`.
- Base solicitada e conferida: `dc879a3b0bfca2806ca09ed5023e6a17992598c8`.
- Tarefa: VTX-289, cofre de segredos para agentes.
- Entregável: `knowledge/seguranca/cofre-de-segredos.md`.
- Decisão preservada: `.env` local fora do Git; GitHub Secrets/Environments para CI/deploy; Bitwarden como cofre; 1Password descartado por custo.

## Reconciliação do que já existia

- `.gitignore` já excluía `.env` e `.env.*`, mantendo apenas `.env.example`.
- `.cursorignore` já excluía os mesmos arquivos do contexto do Cursor.
- `tests/test_segredos.py` já cobria a existência dos documentos do pacote e a menção a Bitwarden/1Password.
- `knowledge/INDEX.md` já indexava o documento como item 89.
- `knowledge/catalogo.yaml` já mantinha o registro do documento, referências e curadoria pendente. A entrega não promove maturidade, proprietário ou revisão sem evidência.
- VTX-062 (ambiente de agentes de nuvem) e VTX-224 (deny rules e segredos fora do contexto) permanecem relações de contexto; não foram alteradas.

## Incremento entregue

O procedimento foi ampliado para especificar papéis e fronteiras entre agente, responsável pelo cofre e executor confiável; menor privilégio por projeto/ambiente; fluxo local; GitHub Actions/Environments; uso administrativo do Bitwarden; proibições de exposição; resposta a suspeita de vazamento; checklist e evidência sanitizada.

A principal ressalva técnica foi explicitada: `.gitignore` e `.cursorignore` não isolam processos. Se agente e executor compartilham usuário/shell irrestrito, não é correto afirmar que o agente usa a chave sem poder lê-la. O fluxo exige executor isolado, allowlist e retorno sanitizado.

## Testes e validações

A suíte em `tests/test_segredos.py` foi ampliada para cobrir:
- decisões de armazenamento e a alternativa descartada;
- separação agente/executor e condição de isolamento;
- controles do workflow e proibições de exposição;
- regras de exclusão do Git e do contexto do Cursor;
- ausência de padrões comuns de credenciais reais no documento.

A suíte integral do repositório e o Ruff devem ser confirmados pelo CI na HEAD do PR. Esta evidência não declara CI verde antes da execução nem substitui o veredito independente.

## Bloqueio nomeado anterior (supersedido pelo fechamento abaixo)

Na entrega documental anterior, o bloqueio era: **não há executor isolado nem integração Bitwarden→executor autorizados e comprovados no escopo atual.** Não havia demonstração de agente acionando operação com credencial sem capacidade de ler o valor, e Secrets/Environments ou permissões efetivas do GitHub não foram inspecionados. VTX-289 permaneceu `em andamento` até o fechamento a seguir.

## Fechamento — executor de referência e evidência sintética

Base conferida: `993a36a248d623a6461e9fd40367db5c811a6d89` (main vigente no despacho). O bloqueio nomeado foi atacado sem A2, custo, conta nova ou segredo real:

- `scripts/executor_seguro.py`: executor confiável de referência. O agente pede operação allowlisted pelo nome lógico; o valor existe só no ambiente do executor (GitHub Secrets/Environments no step de CI ou `.env` local fora do Git, decisão A2-2026-12-12-segredos preservada; Bitwarden como cofre; 1Password descartado por custo, sem reabrir a decisão).
- `scripts/executor_seguro_registro.json`: registro só de metadados (operação, nome da variável, conta de serviço `svc-vtx-core-dev-executor`, projeto, ambiente `dev`, finalidade, escopo exato, revisão até 2027-06-30, origem). É modelo de referência: nenhuma conta, credencial ou Secret real criado ou associado.
- Menor privilégio imposto por código: operações embutidas `verificar-presenca` (`presenca:verificar`) e `assinar-desafio` (`desafio:assinar`); registro com campo de valor/comando, escopo amplo ou `admin:*`, conta fora do padrão `svc-...`, revisão vencida, `prod` sem aprovação registrada, operação duplicada ou fora da allowlist falha fechado.
- `tests/test_executor_seguro.py` (9 testes): com valor sintético só no ambiente do executor, o agente recebe metadados e prova HMAC-SHA256 que o lado do serviço verifica, sem o valor na saída da função, da CLI (inclusive subprocesso) ou das recusas; ambiente divergente, credencial ausente e parâmetro não permitido/inválido são negados; sanitização remove valor conhecido e padrões de credencial.
- Documento `knowledge/seguranca/cofre-de-segredos.md` atualizado com o executor, o registro e a fronteira de isolamento; catálogo ganhou as referências do executor, do teste e desta evidência, mantendo curadoria pendente.

Verificação local do produtor: 9 testes novos verdes e `py_compile` limpo nos arquivos novos. Ruff local indisponível nesta máquina; suíte integral, lint e qualidade ficam para o CI na HEAD do PR, com veredito independente antes do merge. Produtor não mescla.

Limites nomeados fora do aceite, sem fabricar evidência: integração real Bitwarden → executor e primeira conta/credencial real exigem autorização específica (A2 se houver custo/conta nova) e não foram executadas; Secrets/Environments e permissões efetivas não foram consultados nem alterados; o executor não cria isolamento de sistema operacional — deve rodar onde o agente não tem shell nem leitura do ambiente, limite registrado no documento. Nenhum deploy, publicação, custo ou A2 foi realizado; nenhum valor real foi recebido, consultado ou registrado.

## Reconciliação do backlog e do índice

- VTX-289 marcada `concluído` no mestre (aceite preservado nas notas) e no diário de 2026-12-15, sujeita a CI verde e veredito independente na HEAD final exata.
- O documento já constava no `knowledge/INDEX.md` e em `knowledge/catalogo.yaml`; sem duplicação, apenas referências novas no catálogo.
- `knowledge/ROADMAP.md` não é editado manualmente: o revisor independente sincronizou com a main `29cbfa93` (merge do #489/VTX-276) e ressincronizou com a `46f75fa9` (merge do #493/VTX-299) e com a `22dc58ce` (merge do #496/VTX-261 parcial), regenerou o ROADMAP somente pelo gerador oficial `python scripts/gerar_roadmap.py` no mesmo diff e fechou dois furos achados na revisão — CLI sem `--registro` arbitrário (allowlist fixa versionada, sem oráculo HMAC sobre variável fora dela) e conta de serviço amarrada a `svc-<projeto>-<ambiente>-...` — com testes negativos novos.
- Áreas em andamento de outras frentes não foram tocadas.
