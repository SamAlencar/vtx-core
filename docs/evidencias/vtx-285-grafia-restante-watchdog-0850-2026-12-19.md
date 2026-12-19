# VTX-285 — grafia restante do ato de aprovação (parcial nomeada)

Data: 2026-12-19. Base: main `c17e054d`. Status: **parcial nomeada, não
concluída** — `em andamento` no mestre e no diário. Produtor watchdog
08:50, fila de 3 PRs abertos abaixo do teto WIP de 4 de Samuel,
áreas disjuntas de VTX-030/302/292/227/162. Nenhuma das 36 pendentes
do ROADMAP na main atual fecha integral agora sem decisão ou evidência
de Samuel, coleta VTX-076, validação comercial ou concepção aprovada;
este é o passo nomeado executável sem A2 da VTX-285.

## Lacuna reproduzida (só sintético)

Sondagem só com atos sintéticos sobre o contrato de contagem
mesclado reproduziu escapes da mesma classe:

- `quando` em grafia não canônica que o `fromisoformat` aceita
  contava: semana ISO (`2026-W51-4T12:28:00Z`), formato básico
  (`20261217T122800Z`), espaço no lugar do `T`, `t` minúsculo, sem
  segundos, vírgula decimal, fração com mais de seis dígitos
  (truncada em silêncio), deslocamento com segundos
  (`+00:00:00`) e `-00:00`.
- Ato anterior ao roteiro contava, inclusive ano 0001: aprovação de
  ensaio que ainda não existia inflava a contagem.
- `o_que` com caractere de controle, de uso privado ou não atribuído
  contava e, anexado ao texto, disfarçava ato duplicado.
- `o_que` só com letra modificadora contava como descrição.
- Identidade de um caractere ou só dígito (`a`, `0`) contava como
  aprovador identificado.

## Correção no mesmo contrato

- `quando` exige o formato canônico do registro,
  `AAAA-MM-DDTHH:MM:SS[.ffffff]Z` ou `+00:00`, e instante nunca
  anterior ao roteiro (2026-12-17) nem no futuro.
- `o_que` com controle, uso privado, não atribuído ou surrogate
  recusa; letra modificadora sozinha não descreve ato.
- Identidade canônica começa por letra e tem ao menos dois
  caracteres, para produtor e aprovador.
- Controles legítimos preservados: fração curta, `+00:00`,
  identidade curta com letra e dígito (`a1`, `revisor-2`), acento e
  número no `o_que`, cartão de quem decide e veredito de quem não
  produziu. Regressão nova
  `test_produtor_watchdog_0850_grafia_restante` (22 recusadas,
  5 controles) no mesmo arquivo; golden-paths espelhado na mesma
  regra. Limite nomeado: ato repetido com sinônimo no `o_que` ou
  segundos depois segue indistinguível de ato distinto e fica para
  revisão humana do registro, como já declarado.

Ruff indisponível nesta máquina e suíte completa só no CI,
declarados; o gate é o CI na HEAD exata do PR, com revisão
independente. Produtor não revisa nem mescla o próprio PR.

## O que falta, com dono

Nada muda na pendência: dono Samuel, piloto VTX-279 — executar o
walkthrough real no Cursor e no VS Code dele registrando editor e
versão, o que carregou/não carregou, os quatro tempos separados e os
atos de aprovação neste formato; depois, revisão independente do
aceite completo. Sem os dois registros reais, a VTX-285 não fecha e
nenhum agente deve fabricá-los.

## Declaração de reuso

Reaproveitados: `knowledge/engenharia/golden-paths.md` (regra de
contagem e walkthrough já existentes),
`docs/evidencias/vtx-285-autoaprovacao-duplicado-2026-12-18.md`
(contrato anterior e lacuna que ele fechou),
`tests/test_vtx285_exemplo_ponta_a_ponta.py` (contrato ampliado no
mesmo arquivo), `scripts/calibracao_estimativa.py` (padrão de data
canônica recusando semana ISO e formato básico, consultado),
`knowledge/ROADMAP.md` (36 pendentes conferidas na main, nenhuma
fecha integral agora), `backlog/projeto.yaml`,
`backlog/2026-12-19.yaml`, `knowledge/INDEX.md`,
`registro/frequencia-acesso/README.md` e o registro de frequência.
Lacuna procurada e não encontrada: registro real de walkthrough nos
editores — depende do Samuel (VTX-279), não de busca; ruff local
também não encontrado. Nada foi copiado de fora do repositório;
nenhum segredo, dado real/pessoal, custo, publicação ou decisão A2
neste pacote.
