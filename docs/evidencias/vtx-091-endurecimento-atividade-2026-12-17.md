# Evidência — VTX-091: endurecimento fail-closed da fonte de atividade

Data: 2026-12-17. Produtor: subagente de Devi, área disjunta
(VTX-091); PRs abertos conferidos antes de escrever, sem duplicação
das frentes VTX-172/250/160/162/083 nem dos produtores VTX-118/097.
Estado reivindicado: **parcial nomeada** (não concluída). Sem A2
executada, custo, publicação, segredo, dado real/pessoal ou mudança
administrativa. Produtor não mescla nem revisa o próprio PR.

## Aceite e estado anterior

Backlog mestre na `main` `7ac44e9a`: VTX-091, "Interface web:
atividade dos agentes e handoffs", fase F11, entregável
`vtx-acompanhamento/web/`, depende de VTX-096, status
`em andamento`; diário de 2026-12-17 uma entrada `em andamento`;
ROADMAP lista a tarefa. A VTX-096 já fechou com evidência (Access só
para Samuel, teste negativo sem login, só fixture sintética
publicada) e Samuel respondeu a triagem da concepção da plataforma,
mas a etapa 2 (aprofundamento) e a aprovação do desenho seguem
pendentes — aprovar triagem não aprova a tela, e nenhuma UI nova foi
implementada. Tela sintética (acompanhamento PR #11) e fonte
operacional (PR #17) já mescladas e reconciliadas aqui (PR #646).

## Restante executável entregue

Sondagem adversarial somente com dado sintético sobre
`gerador/atividade.py` mesclado reproduziu fail-open: campo
`projeto` do evento sem validação (segredo, e-mail e senha
passavam), padrões de segredo estreitos (nuvem temporária, chave de
API, JWT, `Basic`, atribuição de senha/token, chave privada cifrada,
token partido por zero-width), CPF/CNPJ sem formatação e e-mail
partido por zero-width sem redação, data fora da forma canônica
aceita e chave JSON duplicada escondendo `estado: bloqueado` atrás
de `estado: pronto`.

Correção no mesmo módulo, no `SamAlencar/vtx-acompanhamento` PR #23,
branch `vtx-091-endurecimento-atividade`, HEAD do produtor
`7b8e1864314309f8779c12509889e3d605209105` sobre a main `bcc4db8d`,
revisado independentemente e mesclado como parcial nomeada (HEAD
final `c510006b0e3d75bf224803f2b5396c26df33ae51`, merge
`b28a481ed02ddf48425a98e52f72fa560985d7e8`, CI 2/2 verde na HEAD
final, veredito no comentário 7812305109 daquele PR; o revisor
fechou variantes do mesmo mecanismo: invisíveis fora da lista
original, `Bearer`/`Basic`/`Token` só com letras, chave privada em
minúsculas, atribuição em outra grafia, CPF agrupado com espaços,
e-mail `[at]`/`arroba` e JSON aninhado fundo demais): `projeto`
validado, texto
normalizado (NFKC, sem invisíveis), padrões ampliados sem disparar
em `token_count`/`secret_scanning`, CPF/CNPJ sem formatação
redigidos com dígito verificador válido, data só `AAAA-MM-DD`,
arquivo de handoffs em JSON estrito sem chave duplicada nem constante
não JSON, contrato atualizado e evidência naquele repositório.
Esquema de saída inalterado; `nao_fornecidos` continua significando
ausência de fonte, nunca zero handoffs.

## Verificação

- Acompanhamento: 6 regressões novas sintéticas do produtor em
  `tests/test_atividade.py` (valores montados em runtime) e regressões
  do revisor para as variantes acima; produtor localmente 15 testes
  verdes e 1 pulado (integração com `backlog_lib`, fornecida no CI
  daquele PR), revisor 16 verdes e 1 pulado; CI 2/2 verde na HEAD
  final mesclada.
- Ruff não está instalado no ambiente do produtor e não foi
  executado localmente (declarado); suíte completa deste repositório
  roda no CI do PR de reconciliação.
- Reconciliação aqui: mestre `em andamento` preservado com nota da
  parcial, diário de 2026-12-17 uma entrada, teste de contrato
  estendido, registros de frequência do produtor e do revisor e
  ROADMAP sem diff (status, título e entregável inalterados;
  paridade do gerador no gate qualidade do PR de reconciliação).

## Declaração de reuso

Reutilizados: `gerador/atividade.py` e o contrato da VTX-091
(PR #17), padrões de segredo/dado pessoal do gerador VTX-089 já
espelhados no módulo, exemplo sintético
`gerador/handoffs.synthetic.json`, evidência e teste de contrato
anteriores desta tarefa e o padrão de endurecimento fail-closed com
regressão sintética das entregas de 2026-12-17. Skills: nenhuma
instalada ou executada; nenhuma biblioteca, serviço ou ferramenta
externa nova.

## Limites nomeados

- **Dado real atrás do Access:** autorizar alimentar/servir o JSON
  privado com atividade e handoffs reais é de Samuel (dado
  real/publicação), após o desenho aprovado da concepção (etapa 2
  aguarda as respostas dele) e no portão da semana de uso real da
  VTX-094; a tela continua exibindo só a fixture sintética.
- **Payloads reais de handoff:** seguem declarados e validados por
  quem transfere, com `scripts/validar_handoff.py`, antes de entrar
  na fonte; nada é inferido de diário ou PR.
