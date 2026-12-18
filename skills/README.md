# Skills do arsenal — receitas curtas (VTX-081)

Receitas curtas para o Cursor e para os agentes chamarem os scripts
que já existem no repositório, sem reler o inventário inteiro a cada
tarefa. Cada receita é um `SKILL.md` com frontmatter (`name`,
`description`), comandos exatos, como ler a saída e os limites.
Fonte das rotinas: [inventário do arsenal](../scripts/arsenal/INVENTARIO.md)
(VTX-076). Governança continua valendo: A2 para escopo, custo,
produção, comunicação externa e credencial
([governança](../knowledge/processos/governanca-e-aprovacoes.md));
quem produz não aprova o próprio trabalho.

## Receitas entregues (scripts existentes)

| Receita | Quando | Scripts |
|---|---|---|
| [partida-e-contexto](partida-e-contexto/SKILL.md) | abrir sessão, escolher tarefa e montar contexto | `scripts/doctor.py`, `scripts/partida.py`, `scripts/proxima_tarefa.py`, `scripts/pacote_contexto.py` |
| [verificacao-rapida](verificacao-rapida/SKILL.md) | antes de commit/PR, checks proporcionais ao diff | `scripts/verificar.py` |
| [validacao-documental](validacao-documental/SKILL.md) | mexeu em backlog, ROADMAP, INDEX ou links | `scripts/validar_backlog.py`, `scripts/gerar_roadmap.py`, `scripts/verificar_links.py`, `scripts/validar_index.py`, `scripts/validar_catalogo.py` |
| [medicao-de-uso](medicao-de-uso/SKILL.md) | frequência de acesso e uso do arsenal (VTX-076) | `scripts/arsenal/medir_uso.py` |

## Regras das receitas

- Só chamam scripts versionados neste repositório; nenhum instala
  dependência, baixa código ou acessa a rede por conta própria.
- O contrato (`tests/test_vtx081_skills_arsenal.py`) descobre todo o
  conteúdo de `skills/` e valida cada bloco de comando contra a
  lista permitida exata da receita (script e argumentos; só o id da
  tarefa e as datas da coleta variam, em formato exato): script
  existente fora da receita, o mesmo script sem a flag
  somente-leitura e argumento livre falham, mesmo existindo no
  repositório. Só cerca canônica ```bash; cerca com til ou
  indentada, bloco HTML ou indentado e receita nova fora do índice
  falham. A prosa também é conferida: URL externa, contato,
  documento formatado, padrão de segredo, caractere invisível ou de
  controle e link que sai do repositório, aponta para arquivo
  inexistente ou passa por link simbólico — inclusive interno,
  que aponta para dentro do repositório — falham; a conferência
  caminha os componentes como escritos, sem resolver o caminho
  antes, e alvo percent-encoded, com fragmento/consulta ou para
  arquivo com outro nome (hardlink) também falha. Comando fora do
  bloco cercado, script de outra receita citado na prosa e link com
  título, por referência (em qualquer grafia: citação, lista,
  marcadores de bloco combinados, checklist, nota de rodapé com
  definição no conteúdo, tabulação ou quebra antes do destino)
  ou em HTML/CSS (qualquer elemento com
  `href`/`src`/`srcset`/`action` e afins — inclusive
  `imagesrcset`, `attributionsrc` e destinos do MathML —,
  após atributo entre aspas com `>`, meta refresh ou de
  imagem/URL, elemento `style` com
  `@import`/`url()`/`image()`/`src()` e atributo `style` com
  `url()`/`image-set()`/`image()`/`src()`, inclusive sem aspas, com
  entidade HTML ou escape CSS, destino CSS em atributo de
  apresentação SVG ou outro atributo CSS, base XML, destino
  escondido em elemento de script, manipulador de evento ou
  `handler` (inclusive com namespace) e destinos de
  plugin, applet, animação SMIL mirando atributo de destino ou
  instrução de folha de estilo XML) também falham; texto com
  colchete escapado ou
  aninhado não esconde o alvo da conferência.
- Saída e código de saída são a evidência: ferramenta ausente ou
  comando que falhou nunca vira "aprovado" por presunção.
- Receita não substitui CI nem revisão independente na HEAD exata.
- Skill nova ou alterada é mudança sensível
  ([porta para produção](../knowledge/processos/porta-para-producao.md)):
  PR com etiqueta "precisa do Samuel", CI verde e revisão
  independente; skill de terceiro só entra pela
  [auditoria de skills](../knowledge/seguranca/auditoria-de-skills.md).

## Pendências nomeadas (parcial da VTX-081)

As receitas dos scripts futuros do arsenal ainda não existem porque
os scripts não existem; criá-las agora seria documentar comando que
falha. Elas entram, uma por script, quando cada tarefa fechar:

- VTX-078 — receita do checklist de revisão
  (`scripts/arsenal/revisao.py`), após a coleta da VTX-076.
- VTX-079 — receita das verificações de segurança
  (`scripts/arsenal/seguranca.py`), após a coleta da VTX-076.
- VTX-080 — receita da prontidão pré-deploy
  (`scripts/arsenal/prontidao_deploy.py`), após a coleta da VTX-076.
- VTX-077 foi cancelada: nenhuma receita de scaffold será criada a
  partir dela; o refinamento da VTX-081 é este recorte — receitas
  somente de scripts existentes, restante aguardando VTX-078/079/080.

Coleta da VTX-076: até 2027-01-13. Até lá, a VTX-081 permanece
`aguardando` com esta parcial entregue; fecha quando as três
receitas restantes entrarem com os scripts e o teste de contrato
(`tests/test_vtx081_skills_arsenal.py`) cobrir o conjunto inteiro.
