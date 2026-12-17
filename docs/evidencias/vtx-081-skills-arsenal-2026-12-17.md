# Evidência — VTX-081: skills, receitas curtas do arsenal (parcial nomeada)

Data: 2026-12-17. Produtor: subagente de Devi (a frente do ChatGPT
recusou repetidamente). Sem A2 executado, custo, publicação, segredo
ou dado real. Produtor não mescla nem revisa o próprio PR. Classe
de risco: sensível (skill nova de ferramenta de agente) — PR com
etiqueta "precisa do Samuel", CI verde e revisão independente na
HEAD exata, conforme a porta para produção.

## Aceite

Backlog mestre (`backlog/projeto.yaml`, main `cc2e37de`): VTX-081,
"Skills: receitas curtas que usam o arsenal de scripts",
entregável `skills/`, dependências VTX-077 (cancelada), VTX-078,
VTX-079 e VTX-080 — os três últimos dependem da coleta da VTX-076,
até 2027-01-13. Notas do mestre pediam refinamento por causa da
VTX-077 cancelada. Refinamento entregue: receitas somente dos
scripts que já existem; o restante é parcial nomeada aguardando os
scripts futuros, sem documentar comando que ainda falha.

## Entrega

- `skills/README.md`: índice das receitas, regras (só script
  versionado, saída como evidência, não substitui CI/revisão,
  skill nova é mudança sensível) e pendências nomeadas.
- `skills/partida-e-contexto/SKILL.md`: `doctor.py`,
  `partida.py --check-only`, `proxima_tarefa.py`,
  `pacote_contexto.py`.
- `skills/verificacao-rapida/SKILL.md`: `verificar.py --base main`.
- `skills/validacao-documental/SKILL.md`: `validar_backlog.py`,
  `verificar_links.py`, `validar_index.py`, `validar_catalogo.py` e
  `gerar_roadmap.py` (ROADMAP só pelo gerador).
- `skills/medicao-de-uso/SKILL.md`: `arsenal/medir_uso.py`, com as
  séries separadas da VTX-076 e ausência de amostra como métrica
  indisponível.
- `tests/test_vtx081_skills_arsenal.py`: contrato das receitas
  (frontmatter, tamanho curto, todo script citado existe, nenhum
  comando de script futuro nem proibido, pendências nomeadas,
  backlog em parcial `aguardando` com uma entrada no diário).
- Descoberta: linha de intenção no `knowledge/INDEX.md` e
  atualização da fronteira da VTX-081 no
  `scripts/arsenal/INVENTARIO.md`.
- Reconciliação: mestre e diário de 2026-12-17 (uma entrada),
  registro de frequência do produtor e esta evidência.

## Evidência executada

- Conferência pela API antes de escrever: PRs abertos #621
  (VTX-285) e #622 (VTX-160), áreas disjuntas; nenhum PR da
  VTX-081. Main `cc2e37de`.
- Scripts citados conferidos na árvore da main: os dez comandos
  das quatro receitas apontam para arquivos existentes;
  `revisao.py`, `seguranca.py`, `prontidao_deploy.py` e
  `scaffold.py` não existem e não são citados como comando.
- Teste de contrato executado pelo produtor sobre o pacote
  preparado (estrutura e YAMLs validados localmente); a suíte
  completa e o lint rodam na CI do PR, na HEAD exata, e o revisor
  confere o resultado antes do veredito.
- ROADMAP: status (`aguardando`), título e entregável da VTX-081
  não mudam, portanto o gerador oficial produz o mesmo arquivo e o
  ROADMAP fica fora do diff; o revisor confere a paridade com
  `scripts/gerar_roadmap.py`.

## Declaração de reuso

Reaproveita o inventário e as rotinas candidatas da VTX-076
(`scripts/arsenal/INVENTARIO.md`), o formato `SKILL.md` com
frontmatter das skills já adotadas em `.cursor/skills/`, a
fronteira somente-leitura declarada nos próprios scripts e o
padrão de evidência/reconciliação das entregas recentes. Nenhuma
dependência nova, nenhum script novo e nenhum código copiado de
fora do repositório.

## Limites nomeados (parcial)

- Receita do checklist de revisão: aguarda VTX-078
  (`scripts/arsenal/revisao.py`), após a coleta da VTX-076 até
  2027-01-13.
- Receita das verificações de segurança: aguarda VTX-079
  (`scripts/arsenal/seguranca.py`), mesma coleta.
- Receita da prontidão pré-deploy: aguarda VTX-080
  (`scripts/arsenal/prontidao_deploy.py`), mesma coleta.
- VTX-077 cancelada: nenhuma receita de scaffold; se Samuel quiser
  receita de estrutura inicial de projeto, é tarefa nova.
- As receitas vivem em `skills/` (entregável da tarefa); invólucros
  em `.cursor/skills/` ou `.github/skills/` não foram criados neste
  pacote para não duplicar fonte — se a adoção no editor exigir,
  entra como incremento nomeado com a mesma fonte única.
- VTX-081 permanece `aguardando` (dependência externa de coleta e
  dos três scripts); fecha quando as três receitas restantes
  entrarem e o teste de contrato cobrir o conjunto inteiro.
