# VTX-081 — follow-up documental de superfícies de destino

Data: 2026-12-18. Papel: produtor. Base declarada: main `c73e69ee980ff939655751236f98eaf789fcec2f`, que incorpora o PR #751. Escopo exclusivo: VTX-081.

## Resultado da inspeção estática

A HEAD-base já contém no contrato `_LINK_HTML` e em `tests/test_vtx081_skills_arsenal.py` as famílias que motivaram os PRs #744/#751: funções CSS de destino em atributos de apresentação SVG e em atributos CSS genéricos; SMIL com atributo de destino alternativo e funções de destino nos valores; `xml:base`; `src()`; meta de imagem/URL nas duas ordens; `handler` com namespace; e `xml-stylesheet`. O teste existente também preserva exemplos negativos legítimos: apresentação sem destino, SMIL de opacidade/transform, `xml:lang`, meta de descrição/título, citação em `title`/`data-`/`aria-` e CSS sem função de destino.

A inspeção por leitura não demonstra, por si, que o parser/renderizador consuma todas as grafias de forma equivalente. Para a próxima execução controlada, ficam registradas como sondagens sintéticas ainda NÃO executadas (não são vulnerabilidades confirmadas): (1) comentários CSS inseridos entre nome da função e parêntese ou entre tokens; (2) escapes CSS em nomes de função e em nomes de propriedade, inclusive combinações de escape hexadecimal com terminador whitespace; (3) entidades HTML numéricas/hexadecimais em nomes de atributo e delimitadores; (4) variações de caixa, espaços e quebras permitidos entre nome de elemento/atributo e `=`; (5) instruções XML com espaços/aspas alternativas e prefixos; (6) SMIL com lista de valores contendo separadores e valores alternados, mantendo como controle animações não relacionadas a destino; (7) meta com `itemprop`, nomes compostos e ambas as ordens de `content`; (8) atributos CSS de destino com valores não referenciados, `none`, gradiente e texto de citação como controles de não sobrebloqueio.

## Limite de execução e decisão documental

O conector GitHub permite ler e versionar conteúdo, mas não oferece execução local de Ruff nem da suíte de testes. Não foi alegado resultado de lint, teste ou reprodução dinâmica; não houve alteração de código. Por isso este PR é exclusivamente documental, registrando a parcial nomeada e as sondagens para uma rodada em que Ruff e testes possam ser executados antes de qualquer alteração do validador.

## Reconciliação e pendência

- VTX-081 permanece `aguardando`/parcial; nenhuma conclusão foi inferida.
- Pendência intacta: receitas das VTX-078, VTX-079 e VTX-080 somente depois da coleta da VTX-076, até 2027-01-13; VTX-077 cancelada não gera receita.
- ROADMAP não foi editado nem reconstruído por edição manual. Como status, título e entregável permanecem inalterados, não há mudança semântica a publicar nele; a execução do gerador oficial também não é possível pelo conector.
- Mestre e diário recebem registro aditivo, sem apagar histórico e sem reverter a main.
- Reuso: foram consultados/reaproveitados `tests/test_vtx081_skills_arsenal.py`, `skills/README.md`, `backlog/projeto.yaml`, `backlog/2026-12-18.yaml` e o registro de frequência. Nenhum script foi executado nem alterado.
- Frequência de acesso registrada em arquivo de segmento específico desta rodada, preservando o JSONL histórico sem reescrita.
- Somente dados sintéticos; sem custo, publicação externa, segredos, dados reais/pessoais ou mudanças administrativas.
