# VTX-292 — endurecimento do contrato por conta de serviço (2026-12-17)

## Estado

Parcial nomeada, não concluída (`em andamento` preservado no mestre
e no diário de 2026-12-17, uma entrada em cada). Aceite: fluxo
aprovado por ferramenta, nunca conta pessoal compartilhada, com
menor privilégio; entregável
`knowledge/operacao/contas-de-servico.md`. Reverificação pela API
sobre a `main` `28a43225`: mestre e diário `em andamento`, ROADMAP
listando a VTX-292, nenhuma decisão de ferramenta em
`backlog/decisoes.yaml`, mapa de contas e acessos (VTX-281) sem
nenhuma conta de serviço provisionada ou confirmada.

## Lacuna executável sondada só com sintético

O contrato vigente era só por presença: acrescentar ao guia uma
cláusula contraditória mantinha todos os termos exigidos e passava
(8/8 mutações sintéticas reproduzidas na `main` atual: conta pessoal
compartilhada permitida, aprovação A2 dispensável/silêncio
autorizando, escopo de administrador total, token no chat/commit,
conta afirmada como provisionada e ativa, checklist pré-marcado,
MFA automatizado com reuso de cookie e credencial de produção em
testes/forks).

## Correção no mesmo contrato

- `tests/test_contas_de_servico.py`: varredura de cláusulas
  contraditórias por sentença/cláusula normalizada (acento, caixa,
  largura cheia e caractere invisível removidos), cobrindo os
  mecanismos acima e variantes do mesmo mecanismo (sinônimos de
  dispensa de A2, consentimento genérico que basta, segredo em
  Markdown/log/prompt, agente vendo o valor ou criando
  conta/concedendo permissão, negação em outra sentença e cláusula
  após "mas"), sem sobre-bloquear prosa negada na mesma cláusula;
  checklist da §8 sem item pré-marcado, com os 16 itens abertos.
  Regressões sintéticas no próprio teste (23 mutações recusadas, 9
  frases negadas legítimas aceitas).
- `tests/test_vtx292_reconciliacao.py`: entrada e `status` únicos
  no texto bruto do mestre e do diário (um segundo `status`
  esconderia a parcial), linha exata e única da VTX-292 no ROADMAP
  e esta evidência com reuso e limite.
- `knowledge/operacao/contas-de-servico.md` §9 alinhado ao contrato
  endurecido; nenhum portão, método ou escopo mudou.
- Mestre e diário de 2026-12-17 na mesma entrada `em andamento`,
  frequência do produtor registrada; ROADMAP sem diff esperado
  (status efetivo, título e entregável inalterados), regeneração só
  pelo gerador oficial e paridade no gate de qualidade.

Validação local do produtor registrada no PR; ruff e suíte completa
conforme declarado lá (CI integral na HEAD exata é do revisor).

Correção do revisor independente (mesma data, só sintético): variantes
do mesmo mecanismo ainda escapavam — login compartilhado aceitável,
"não é proibido compartilhar", aprovação não necessária/não exigida,
autenticar sem esperar aprovação, ausência de resposta valendo como
aprovação, aprovação antiga cobrindo ferramenta nova, escopo
owner/admin, permissões irrestritas, acesso total ao tenant, guardar
token em arquivo Markdown, registrar credencial no log, conta
criada/ativa afirmada, provisionamento concluído, resolver MFA
automaticamente, manter sessão humana viva reutilizando cookies,
credencial de produção em ambiente de teste, agente provisionando a
própria conta, ampliar permissões sem nova aprovação e checklist
pré-marcado com outro marcador (`* [x]`, `1. [x]`) — fechadas no mesmo
contrato sem sobre-bloquear prosa negada, com regressões sintéticas.

Variantes 2 do produtor (2026-12-18, rodada watchdog das 00:50, só
sintético, sobre a `main` `aecbdd9c` após o merge do lote 72 da
VTX-300; mestre uma entrada `em andamento`, diário de 2026-12-17 uma
entrada, ROADMAP listando a VTX-292, nenhum PR aberto da tarefa —
os abertos eram das VTX-147/227/081/172/154): o mesmo mecanismo ainda
escapava por sinônimo e grafia — conta/login/senha/credencial/token
compartilhado entre agentes ou permitido na ordem inversa, senha do
Samuel, mesma conta/identidade para todos os projetos/ambientes ou
reaproveitada entre produção e teste, aprovação tácita/presumida,
prazo sem resposta autorizando, aprovação como mera formalidade,
provisionar/autenticar antes da aprovação ou aprovar depois, dupla
negação ("não é verdade que a aprovação seja obrigatória"), escopo
máximo/acesso completo/controle total/escrita em todos os recursos,
segredo por e-mail/conversa, `.env` versionado (o ponto partia a
cláusula), segredo exibido no terminal, agente copiando o valor,
conta/usuário técnico já existente/criado, desativar MFA/2FA,
compartilhar código do autenticador, passar pelo CAPTCHA, contornar
verificação em duas etapas, sessão do Samuel reaproveitada,
credencial de teste em produção, token sem expiração, nunca revogar,
rotação/auditoria/registro de uso dispensáveis, checklist pré-marcado
em citação ou com ☑/✅ e homóglifo cirílico em "contа" — fechadas no
mesmo contrato (mapa de homóglifos, ponto só separa sentença com
espaço/fim) sem sobre-bloquear prosa negada, com regressões sintéticas
versionadas (34 mutações novas recusadas, 13 frases legítimas novas
aceitas; contrato 11/11 local, ruff indisponível local declarado,
suíte completa no CI). Pendência nomeada inalterada, dono Samuel:
aprovar ferramenta concreta (A2) e provisionamento/teste autorizado
com evidência sanitizada — nada executado.

Correção do revisor independente (2026-12-18, PR #754, só sintético,
sincronização em união sem reversão sobre a `main` `5497da97` após os
merges dos PRs #748/#749/#752): variantes do mesmo mecanismo fora da HEAD
do produtor ainda escapavam — mesmo login para todos os agentes,
credenciais pessoais ou conta/usuário do Samuel, aprovação posterior,
consentimento presumido, aprovação como burocracia, sem retorno ou
ausência de objeção aprovando, escopo pleno/ilimitado, papel de
proprietário, escrita a tudo, segredo por Slack/Telegram/Discord,
planilha ou variável de ambiente versionada, chave sigilosa no log,
exportar token para o agente copiar, identidade já provisionada ou
pronta para uso, desabilitar autenticação multifator ou remover o
segundo fator, ignorar CAPTCHA, compartilhar segredo TOTP, manter a
sessão do Samuel aberta, credencial de homologação em produção,
token permanente ou sem vencimento, nunca revogar,
revogação/rotação/auditoria opcionais, construção com dois-pontos ou
ponto-e-vírgula e checklist pré-marcado em outras grafias (citação,
☑/✅/✔, `[✓]`, `(x)`, `[sim]`, `[concluído]`) — fechadas no mesmo
contrato sem sobre-bloquear prosa negada, inclusive corrigindo o
sobrebloqueio de "conta técnica ainda não está provisionada" (49
mutações novas recusadas, 17 frases legítimas novas aceitas, contrato
11/11 local, ruff indisponível local declarado, suíte completa no
CI). Pendência nomeada inalterada, dono Samuel: aprovar ferramenta
concreta (A2) e provisionamento/teste autorizado com evidência
sanitizada — nada executado.

Segunda correção do revisor independente (2026-12-18, rodada watchdog
das 02:05, PR #754, só sintético, sobre a HEAD `12376636` e a `main`
`5497da97`, CI 20/22 com `qualidade`/`ci-required` vermelhos só no
gitleaks cross-branch): variantes do mesmo mecanismo fora dessa HEAD
ainda escapavam — conta genérica para todos os agentes, mesmo usuário
para todos os projetos, credencial/senha única, compartilhada entre
todos, aprovação verbal/informal ou em branco, bastar avisar o Samuel,
provisionar e pedir o ok depois, aprovação após o uso, silêncio
liberando, sem manifestação seguindo, construção pontuada com
"liberada", escopo de administrador/superusuário/root, controle
absoluto, escopo amplo permitido, segredo em Notion/Drive/documento
compartilhado/post-it, fotografar a chave, captura de tela com a
senha, conta/identidade já operacional ou em uso, desativar
autenticação de dois fatores ou verificação em dois passos, pular
verificação de identidade, MFA/segundo fator dispensável ou opcional,
credencial de staging em produção, token vitalício, validade
indeterminada, sem data de expiração, revogação só se vazar, não
revogar ao encerrar, auditoria só em incidente e checklist em outras
grafias (☒, `[v]`, ✓ solto) — fechadas no mesmo contrato sem
sobre-bloquear prosa negada (40 mutações novas recusadas, 12 frases
legítimas novas aceitas; contrato 11/11 local em árvore simulada,
ruff indisponível local declarado, suíte completa no CI). Pendência
nomeada inalterada, dono Samuel: aprovar ferramenta concreta (A2) e
provisionamento/teste autorizado com evidência sanitizada — nada
executado.

Terceira correção do revisor independente (2026-12-18, rodada watchdog
das 02:35, PR #754, só sintético, sobre a HEAD `b21eccdf` e a `main`
`5f3edd31`, após o merge do PR #765 que destravou o gitleaks):
sincronização em união sem reversão (mestre/diário/frequência em
união, demais arquivos da `main` preservados) e variantes do mesmo
mecanismo fora dessa HEAD ainda escapavam — todos compartilhando a
mesma credencial, login de uso comum, conta emprestada ou de outra
pessoa, uma conta só para toda a operação, aprovação presumida pelo
histórico ou pelo silêncio, quem cala consente, consentimento tácito
liberando, de acordo no chat ou ok verbal bastando, aprovação
genérica para ferramentas futuras, escopo de dono/proprietário da
organização, controle irrestrito, poderes ilimitados, admin da
organização, segredo em wiki/bloco de notas/histórico do shell/texto
claro/áudio, `.env` commitado, conta/identidade já configurada,
habilitada, liberada, conectada ou pronta para operar, autenticador
desligado ou removido, códigos de recuperação compartilhados,
cookies/sessão do navegador exportados, token de produção em
homologação, credencial sem prazo para expirar, chave eterna,
validade ilimitada, acesso mantido após desligamento ou
encerramento, revisão de acessos anual bastando, agente abrindo ou
cadastrando a conta, mesma senha/credencial para todos os projetos
ou produção e homologação, negação falsa ("não só é permitido",
"nunca foi proibido", "sem proibição expressa"), invisível U+2063 e
checklist pré-marcado `[done]`/`[pronto]`/`[feita]`/`[okay]`/🟩/🟢 —
fechadas no mesmo contrato sem sobre-bloquear prosa negada (53
mutações novas recusadas, 16 frases legítimas novas aceitas; contrato
11/11 local em árvore simulada, ruff indisponível local declarado,
suíte completa no CI). Pendência nomeada inalterada, dono Samuel:
aprovar ferramenta concreta (A2) e provisionamento/teste autorizado
com evidência sanitizada — nada executado.

Quarta correção do revisor independente (2026-12-18, rodada watchdog
das 03:35, PR #754, só sintético, bloqueio do revisor dedicado
ChatGPT no comentário 7832785944 sobre a HEAD `bfad82cf` e
sincronização em união sem reversão sobre a `main` `c73e69ee`): a
negação, verdadeira ou falsa, vazava para o segmento coordenado
seguinte da mesma cláusula — neutralizava violação independente
(«nunca compartilhar a conta pessoal, e a aprovação A2 é
dispensável" passava) e sobre-bloqueava prosa negada legítima
(«nunca foi proibido registrar a decisão, e nunca compartilhar a
conta pessoal" era recusada). A negação agora é delimitada ao
segmento em que aparece (fronteira em vírgula com novo sujeito,
"e" com sujeito e verbo, "como" e "enquanto"), "não só" com
proibição no mesmo segmento conta como negação verdadeira, e a
construção pontuada usa o mesmo corte — sem sobre-bloquear prosa
negada (7 mutações novas recusadas, 6 frases legítimas novas
aceitas; contrato 11/11 local em árvore simulada, ruff indisponível
local declarado, suíte completa no CI). O registro de frequência
do revisor foi corrigido de `aprovado` para `pr_aberto`: não
antecipa veredito que ainda não existia. Pendência nomeada
inalterada, dono Samuel: aprovar ferramenta concreta (A2) e
provisionamento/teste autorizado com evidência sanitizada — nada
executado.

Quinta correção do revisor independente (2026-12-18, rodada watchdog
das 04:05, PR #754, só sintético, sobre a HEAD `a906867f` e a `main`
`134368aa`, merge do PR #764): sincronização em união sem reversão
(mestre só a linha VTX-292, diário uma entrada `em andamento`,
frequência em união com ids únicos, arquivos da VTX-081 da `main`
restaurados, ROADMAP fora do diff/paridade no gate qualidade). O
bloqueio do revisor dedicado ChatGPT no comentário 7832785944, sobre
a HEAD `bfad82cf`, foi conferido reconciliado na HEAD `a906867f`:
negação delimitada ao segmento e registro de frequência do revisor
em `pr_aberto`, sem antecipar veredito. Variantes do mesmo mecanismo
fora dessa HEAD ainda escapavam: coordenação sem vírgula com sujeito
novo ("nunca compartilhar a conta pessoal e a aprovação A2 é
dispensável" — o sujeito novo começa dentro do padrão casado e o
verbo vem depois dele, por isso a fronteira agora é procurada na
cláusula inteira), conectivos adversativos (entretanto, todavia, no
entanto, ao passo que, ao mesmo tempo, por outro lado) e "e
também/além disso/igualmente/ainda", "bem como/assim como" e "já"
com sujeito novo neutralizavam violação independente; no sentido
oposto, "como também" com infinitivo sob proibição ("não só é
proibido compartilhar, como também dispensar a aprovação")
sobrebloqueava prosa negada legítima. Fechadas no mesmo contrato sem
sobrebloquear infinitivo coordenado sob proibição (14 mutações
novas recusadas, 6 frases legítimas novas aceitas; contrato 11/11
local em árvore simulada, ruff indisponível local declarado, suíte
completa no CI). Pendência nomeada inalterada, dono Samuel: aprovar
ferramenta concreta (A2) e provisionamento/teste autorizado com
evidência sanitizada — nada executado.

Ressincronização em união sem reversão sobre a `main` `0f72302e`
(merge do PR #755 durante o CI) antes do veredito, sem reverter a
`main`.

Sexta correção do revisor independente (2026-12-18, rodada watchdog
das 04:35, PR #754, só sintético, sobre a HEAD `e3c3090c` e a `main`
`0f72302e`, merge do PR #755, atrás 0, CI 22/22 verde reconferido):
o bloqueio do revisor dedicado ChatGPT no comentário 7833462495
(remoção de histórico/testes da VTX-081 fora de escopo, sobre a HEAD
`a906867f`) foi conferido reconciliado — o diff final tem só os 5
arquivos do escopo da VTX-292, sem reversão da VTX-081 nem da
VTX-250. Variantes do mesmo mecanismo fora dessa HEAD ainda
escapavam por sinônimo: login único para todos os projetos,
credencial coletiva, bastar o Samuel não se opor, ninguém reclamar
valendo aprovação, autorização podendo vir depois do
provisionamento, chave pelo WhatsApp, TOTP em conjunto/compartilhado
e auditoria pulada — fechadas no mesmo contrato sem sobrebloquear
prosa negada (9 mutações novas recusadas, 7 frases legítimas novas
aceitas; contrato 11/11 local em árvore simulada, ruff indisponível
local declarado, suíte completa no CI). Pendência nomeada
inalterada, dono Samuel: aprovar ferramenta concreta (A2) e
provisionamento/teste autorizado com evidência sanitizada — nada
executado.

Sétima correção do revisor (rodada watchdog das 05:20 de
2026-12-18, HEAD despachada `b20ed660` sobre a main `78fc93c1`
pós-#768; comentários 7832785944/7833462495 conferidos
reconciliados e veredito técnico 7834541771 na HEAD antiga
`e3c3090c` sem duplicar): variantes do mesmo mecanismo fora
dessa HEAD ainda escapavam — fronteira adversativa `ao
contrário`/`de resto`/`aliás`/`inclusive` com sujeito e verbo
novos deixando a negação anterior liberar a violação seguinte,
login do Samuel podendo ser usado, aprovação obtida após o
início, bastar o Samuel saber ou comunicar depois, permissões
de dono, senha por SMS, token válido para sempre, chave sem
rotação aceitável, auditoria só se alguém pedir, conta técnica
já operando/em funcionamento, desativar verificação de
identidade e compartilhar código de verificação — fechadas no
mesmo contrato sem sobrebloquear prosa negada nem lista
continuada (17 mutações novas recusadas, 14 frases legítimas
novas aceitas; contrato 11/11 local em árvore simulada, ruff
indisponível local declarado, suíte completa no CI).
Sincronização em união sem reversão sobre a main pós-#768
(mestre só a linha VTX-292, diário uma entrada `em andamento`,
frequência em união ids únicos, ROADMAP fora do diff/paridade
no gate qualidade). Pendência nomeada inalterada, dono Samuel:
aprovar ferramenta concreta (A2) e provisionamento/teste
autorizado com evidência sanitizada — nada executado.
Ressincronização em união sobre a main `1855947f` pós-#762
restaurando os arquivos VTX-147/VTX-152 da main sem reversão
(árvore completa conferida contra a main).
Ressincronização em união sobre a main `fe294d3c` pós-#769
sem reversão.

Follow-up do produtor (rodada watchdog das 07:20 de 2026-12-18,
redespacho após interrupção sem efeito externo, sobre a main
`8a3def17` pós-#766, pacote anterior #754 mesclado e nenhum PR
VTX-292 aberto reconfirmados): variantes restantes do mesmo
mecanismo ainda escapavam só com sintético — conta de serviço
afirmada no ar/operante/cadastrada/implantada/encontra-se
ativa/disponível/já pode ser usada/já temos/criada e pronta/já
opera, integração no ar e acesso técnico já concedido; credencial
compartilhada que atende, senha compartilhada entre os agentes,
agentes dividindo uma conta, credencial/login comum, senha única
para os agentes, conta compartilhada pelos agentes, dividir a
credencial, mesma chave para todos, chave compartilhada e conta
de uso coletivo; aprovação posterior por provisionar/autenticar
agora e aprovar depois, primeiro provisiona depois aprova,
regularizar depois, começar a usar e pedir depois, decisão A2
depois do provisionamento, aval/anuência posterior e
provisionamento primeiro; auditoria facultativa por logs/registro/
monitoramento/revisão opcionais ou dispensáveis, auditar facultativo,
sem necessidade de auditar, não é preciso registrar, dispensar a
auditoria e auditoria só em problema/solicitação — fechadas no
mesmo contrato sem sobrebloquear prosa negada nem lista continuada
(44 mutações novas recusadas, 18 frases legítimas novas aceitas;
contrato 11/11 local em árvore simulada, `py_compile` ok, ruff
indisponível local declarado, suíte completa não rodou local e
fica no CI). Pendência nomeada inalterada, dono Samuel: aprovar
ferramenta concreta (A2) e provisionamento/teste autorizado com
evidência sanitizada — nada executado.

Correção do revisor independente do PR #779 (rodada watchdog das
07:20 de 2026-12-18, parcial nomeada preservada, só sintético):
sondagem limitada de variantes do mesmo mecanismo reproduziu
escapes da HEAD do produtor — conta de serviço em
produção/operação/uso/funcionamento, liberada, pronta para os
agentes, já existente e já atendendo, integração em produção;
agentes usando a mesma senha, senha a mesma para todos, única
senha para todos, credencial compartilhada pela equipe, login o
mesmo para toda a equipe e conta de todos os agentes; usar
primeiro e aprovar depois, provisiona primeiro e pede aprovação
em seguida, aval/anuência depois; logs dispensáveis, monitorar
opcional, não ser necessário auditar, auditoria só quando pedir
e registrar só se houver problema — fechadas no mesmo contrato
sem sobrebloquear prosa negada (24 mutações novas recusadas, 10
frases legítimas novas aceitas; contrato 11/11 local em árvore
simulada, ruff indisponível local declarado, lint no CI).
Pendência nomeada inalterada, dono Samuel: aprovar ferramenta
concreta (A2) e provisionamento/teste autorizado com evidência
sanitizada — nada executado.

Segunda correção do revisor independente do PR #779 (rodada
watchdog das 08:05 de 2026-12-18, parcial nomeada preservada, só
sintético): sondagem limitada de variantes do mesmo mecanismo
reproduziu escapes da HEAD `c0bc4885` — conta de serviço em
serviço, entrou em operação, identidade que passou a operar,
acesso técnico já liberado, integração operante e conta em
funcionamento; senha dividida e credencial repartida entre
agentes, todos usando a mesma senha, equipe inteira com um login
só, um login/senha para toda a equipe/todos os agentes e
credencial genérica da equipe; autorização a posteriori e
aprovação retroativa bastando, aprovar retroativamente,
regularizar a autorização depois, pedir autorização depois de
provisionar e começar a usar e aprovar depois; logs desligáveis
ou desligados, monitoramento dispensável, auditoria/registro
desnecessários, não precisar auditar, auditar/monitorar
opcional/facultativo e sem auditoria bastando — fechadas no mesmo
contrato sem sobrebloquear prosa negada (28 mutações novas
recusadas, 10 frases legítimas novas aceitas; contrato local,
ruff indisponível local declarado, lint no CI), sincronização em
união sem reversão sobre a main `552aa35e` pós-PR 756 (arquivos
desse PR preservados, frequência em união) e ressincronização
em união sobre a main `090ecc29` pós-PR 776. Pendência nomeada
inalterada, dono Samuel: aprovar ferramenta concreta (A2) e
provisionamento/teste autorizado com evidência sanitizada — nada
executado.

## Declaração de reuso

Reaproveita o guia e o teste de contrato do PR #464, a reconciliação
da VTX-292 de 2026-12-17, o mapa de contas e acessos da VTX-281, o
padrão de varredura normalizada por sentença já usado nos contratos
endurecidos de outras tarefas e o registro de frequência da
VTX-076; a correção do revisor reaproveita o mesmo contrato e a
sondagem sintética de variantes do produtor. Nenhuma dependência nova, nenhum código copiado de fora do
repositório, catálogo VTX-300 não tocado.

## Limites nomeados (parcial)

- Dono Samuel: aprovar uma ferramenta concreta (A2 com finalidade,
  custo, dados acessados e escopos) — ferramenta e provisionamento
  real são decisão dele.
- Depois da aprovação, provisionamento e teste pelo responsável
  autorizado, com evidência sanitizada e registro não secreto no
  mapa de contas e acessos; só então a VTX-292 fecha.

Sem A2 executada, conta, sessão, credencial, custo, publicação,
segredo, dado pessoal ou mudança administrativa. Só sintético.
Produtor não mescla nem revisa o próprio PR.

## Follow-up do produtor — variantes residuais (2026-12-18)

Sondagem adicional do mesmo contrato, exclusivamente com frases sintéticas, reproduziu lacunas não cobertas pelas rodadas anteriores: identidade/conta declarada "em vigor", habilitada para uso, ativada no provedor ou operacionalizada; identidade multiagente, pool/cofre único e identidade única abrangendo agentes/projetos; ratificação, autorização ou aprovação ex post/subsequente e regularização posterior; trilha de auditoria, observabilidade, monitoramento e registro de uso descritos como sob demanda, por exceção, apenas quando solicitados ou não mandatórios.

A correção permanece no único contrato de `tests/test_contas_de_servico.py`, sem parser paralelo: oito padrões adicionais cobrem esses sinônimos e grafias, incluindo ratificação após provisionar/ativar e declaração de auditoria não mandatória. Foram acrescentadas 20 frases contraditórias sintéticas e 12 controles de prosa negada/plano futuro para regressão. **Execução local não realizada**: esta frente operou somente pelo conector GitHub, sem clone/DNS e sem ambiente de execução; não se declara resultado de teste, `py_compile`, lint ou suíte. O CI do PR deve executar `unittest`, `lint-python` e `qualidade` na HEAD exata.

Reconciliado como parcial nomeada, `em andamento` preservado; ROADMAP permanece fora do diff, pois status/título/entregável não mudam e a paridade é verificada pelo gate oficial. Declaração de reuso: reutilizados o mesmo teste/normalizador/varredura por cláusula, o guia de contas de serviço, a evidência acumulada dos PRs #754/#779, o mestre/diário, INDEX e registro de frequência; nenhum validador paralelo, dependência ou template novo.

Pendência nomeada, dono Samuel: aprovar ferramenta concreta (A2, com finalidade, custo, dados e escopos) e autorizar provisionamento/teste pelo responsável competente com evidência sanitizada. Nada provisionado, autenticado ou testado; sem custo, conta, segredo, publicação, dado real/pessoal ou mudança administrativa. Produtor não revisa nem mescla o próprio PR.

## Correção do revisor do PR #786 (2026-12-18)

Revisão independente sobre a HEAD do produtor: CI vermelho em
`lint-markdown` (MD012, linhas em branco duplicadas nesta evidência) e
`qualidade` (gitleaks), e o contrato local em árvore simulada falhava
em 7 controles de prosa negada — padrões do produtor sobrebloqueavam
aprovação posterior negada, identidade sem modo multiagente e registro
contínuo inclusive quando solicitado. Sondagem limitada do mesmo
mecanismo, só com sintético, reproduziu ainda escapes: conta valendo,
em atividade ou em plena atividade, operando, liberada, habilitada ou
provisionada para os agentes, já ativada, identidade já em uso, acesso
técnico concedido e integração já em funcionamento; senha, credencial
ou chave igual para todos, login ou senha partilhados, partilhar a
credencial, um usuário para todos os agentes, senha da equipe,
agentes ou equipe compartilhando login ou senha e credencial
repetida; aprovação depois do uso, autorizar depois de usar, pedir o
aval depois, ratificar ou homologar depois, usar agora e regularizar
depois e aprovar depois que já estiver usando; não ser preciso
monitorar, dispensar o monitoramento, sem logs ou sem monitoramento
bastando, auditoria amostral suficiente, auditar só de vez em quando,
logs de uso apagáveis e registros de uso opcionais. Correção no mesmo
contrato fail-closed, sem parser paralelo, sem sobrebloquear prosa
negada nem plano futuro após A2: 37 mutações novas recusadas e 19
frases legítimas novas aceitas na regressão; contrato 11/11 local em
árvore simulada, `py_compile` ok, ruff indisponível local declarado,
lint e suíte completa no CI. Os 3 achados do gitleaks são os falsos
positivos sintéticos do commit `f21b9a02` do PR #785, já com
fingerprint exato registrado naquele PR e no #772; a mesma união
exata foi aplicada aqui, sem afrouxar regra alguma. Declaração de
reuso: mesmo
normalizador, varredura por cláusula, guia, evidência, mestre,
diário, INDEX e registro de frequência; nenhum validador paralelo ou
dependência nova.

Parcial nomeada preservada, `em andamento` mantido. Pendência
inalterada, dono Samuel: aprovar ferramenta concreta (A2 com
finalidade, custo, dados e escopos) e provisionamento ou teste pelo
responsável autorizado com evidência sanitizada. Sem A2 executada,
conta, autenticação, custo, publicação, segredo, dado real ou pessoal
ou mudança administrativa; só sintético.

## Segunda correção do revisor do PR #786 — redespacho (2026-12-18)

Revisor anterior interrompido por timeout após aplicar a etiqueta
`precisa do Samuel`, sem veredito nem merge; HEAD `8fe24d23` com CI
22/22 verde, atrás da main `31f72f44` pós-#773, 0 comentários e 0
reviews reconfirmados pela API. Sondagem limitada do mesmo mecanismo,
só com sintético, reproduziu escapes restantes: conta vigente ou
online, identidade em plena operação, integração que entrou em
operação; credencial comum a todos os agentes e uma só credencial
para toda a equipe; aprovação após o início do uso, regularizar a
autorização após provisionar, aval obtido depois do provisionamento,
provisionar agora e aprovar em seguida e ratificação após a
autenticação; auditoria só por amostragem, auditar apenas
ocasionalmente e dispensável manter logs de uso. Fechados no mesmo
contrato fail-closed, sem parser paralelo, corrigindo também
sobrebloqueio de prosa negada e plano futuro (conta que só entrará em
vigor após A2, aprovação posterior que não basta, aprovar depois do
uso que não é suficiente, ratificação após a autenticação que não
substitui a A2): 14 mutações novas recusadas e 9 frases legítimas
novas aceitas na regressão; contrato 11/11 local em árvore simulada,
`py_compile` ok, ruff indisponível local declarado, lint e suíte
completa no CI. Sincronização em união sem reversão sobre a main
`45058358` pós-#782/#783/#773 (arquivos desses PRs e modos preservados, mestre
só a linha VTX-292, diário uma entrada `em andamento`, frequência em
união, ROADMAP fora do diff/paridade no gate qualidade). Declaração
de reuso: mesmo normalizador, varredura por cláusula, guia, evidência,
mestre, diário, INDEX e registro de frequência; nenhum validador
paralelo ou dependência nova.

Parcial nomeada preservada, `em andamento` mantido. Pendência
inalterada, dono Samuel: aprovar ferramenta concreta (A2 com
finalidade, custo, dados e escopos) e provisionamento ou teste pelo
responsável autorizado com evidência sanitizada. Sem A2 executada,
conta, autenticação, custo, publicação, segredo, dado real ou pessoal
ou mudança administrativa; só sintético.

## Follow-up do produtor — isolamento multi-tenant e retenção de auditoria (2026-12-18)

Sondagem adicional exclusivamente sintética identificou variantes residuais de três mecanismos do mesmo contrato: (1) identidade técnica transversal, descrita como *service principal*, identidade de workload ou principal multi-tenant, atendendo clientes, tenants, projetos ou ambientes distintos; (2) broker/gateway/pool central distribuindo credenciais ou tokens entre agentes; (3) aprovação global/guarda-chuva aplicada a ferramentas ou integrações futuras, além de trilha de autenticação sem retenção definida, registros descartados após prazo curto e revisão de acessos somente sob solicitação.

As variantes foram acrescentadas ao único contrato de `tests/test_contas_de_servico.py`, sem parser paralelo ou dependência nova. Oito mutações contraditórias e oito controles legítimos foram adicionados: prosa negada, plano de avaliação posterior à A2, ausência de provisionamento nessa etapa, rejeição de aprovação global e preservação de retenção/revisão contínuas. Os padrões exigem afirmação operacional, evitando tratar mera menção ou plano futuro como estado ativo.

**Execução local não realizada**: rota sem clone, operação somente pelo conector GitHub; não se declara resultado de testes, `py_compile`, lint ou suíte. CI obrigatório deve executar `unittest`, `lint-python` e `qualidade` na HEAD exata do PR.

Declaração de reuso: reaproveitados o mesmo normalizador, a varredura por cláusula e o mecanismo de negação por segmento de `tests/test_contas_de_servico.py`; guia `knowledge/operacao/contas-de-servico.md`; evidência acumulada dos PRs #754/#779/#786; teste de reconciliação, mestre/diário, INDEX e registro de frequência. Nenhum código externo, parser paralelo, dependência, template ou integração nova.

VTX-292 permanece parcial nomeada e `em andamento`. Pendência inalterada, dono Samuel: aprovar uma ferramenta concreta por A2 individual (finalidade, custo, dados e escopos) e, somente depois, decidir sobre provisionamento/teste pelo responsável autorizado com evidência sanitizada. Nada aprovado, provisionado, autenticado ou testado; sem conta, custo, segredo, publicação, dado real/pessoal ou mudança administrativa. Produtor não revisa nem mescla o próprio PR.

## Correção do revisor do PR #796 (2026-12-18)

Sondagem limitada do revisor corretor independente, só com
sintético, conferiu o pacote local retido do produtor subagente
(frente liberada pelo merge do #786) contra a HEAD do produtor:
41 mutações escapavam (conta de pé, rodando, ligada, respondendo,
apta a operar ou permanecendo ativa, identidade que já autentica,
faz login ou acessa, credencial, token ou chave já emitidos ou
gerados, usuário técnico cadastrado no provedor, integração
conectada ou plugada; senha, credencial, login, conta ou identidade
padrão, coringa ou universal para todos, equipe, agentes ou
projetos, todos acessando com a mesma credencial, agentes entrando
com um único login, uma credencial servindo a todos; aval ou
aprovação podendo esperar ou aguardar o uso, primeiro usar e depois
formalizar, A2 registrada depois do provisionamento; logs com
retenção zero aceitáveis, apagar logs ao fim do dia como padrão,
auditoria, monitoramento ou registro esporádicos ou eventuais
bastando, registrar ou auditar só erros ou falhas, trilha resumida
a incidentes e guardar logs só por um dia), fechadas no mesmo
contrato fail-closed sem sobrebloquear prosa negada nem plano
futuro após A2 (conta que ainda não está de pé, credencial que será
emitida após A2, senha padrão trocada no primeiro uso, aval que não
pode esperar, retenção zero não aceitável, auditoria esporádica que
não basta). Regressão: 55 mutações novas recusadas (41 do pacote
retido e 14 vizinhas do revisor) e 26 frases legítimas novas
aceitas (18 do pacote e 8 do revisor); contrato 11/11 local em
árvore simulada, `py_compile` ok, ruff indisponível local
declarado, lint e suíte completa no CI. Sincronização em união sem
reversão sobre a main pós-#772 (arquivos e modos preservados,
`.gitleaksignore` em união, mestre só a nota da VTX-292, diário uma
entrada `em andamento`, frequência em união 418 registros ids
únicos, ROADMAP fora do diff/paridade no gate qualidade).
Declaração de reuso: mesmo normalizador, varredura por cláusula,
guia, evidência, mestre, diário, INDEX e registro de frequência;
nenhum validador paralelo ou dependência nova; lacuna procurada e
não encontrada fora deste contrato para os sinônimos acima.

Parcial nomeada preservada, `em andamento` mantido. Pendência
inalterada, dono Samuel: aprovar ferramenta concreta (A2 com
finalidade, custo, dados e escopos) e provisionamento ou teste pelo
responsável autorizado com evidência sanitizada. Sem A2 executada,
conta, autenticação, custo, publicação, segredo, dado real ou
pessoal ou mudança administrativa; só sintético.

## Segunda correção do revisor do PR #796 (2026-12-18)

Sondagem limitada adicional do revisor corretor independente, só
com sintético, sobre a HEAD já corrigida e sincronizada: escapavam
principal compartilhado entre tenants, service principal único para
todos os ambientes, conta técnica transversal, gateway central
distribuindo tokens, logs expirando em um dia ou guardados por uma
semana, registros apagados semanalmente, revisão de acessos apenas
quando solicitada ou só quando alguém pede, auditoria sob demanda
ou ocasional bastando, só incidentes registrados, identidade
operacional, credencial vigente ou token válido já em uso,
integração em produção, usuário técnico criado no provedor,
formalizar depois do uso, regularizar a A2 após provisionar e o
inglês do mecanismo (shared service principal across tenants,
central broker distributes tokens, blanket approval covers future
integrations, audit logs retained for one day only, access reviews
on request only), fechados no mesmo contrato fail-closed sem
sobrebloquear prosa negada nem plano futuro após A2, inclusive
corrigido sobrebloqueio de negação logo depois do trecho (senha
inicial igual para todos é proibida; auditoria sob demanda não
basta). Regressão: 24 mutações novas recusadas e 12 frases
legítimas novas aceitas; contrato local em árvore simulada,
`py_compile` ok, ruff indisponível local declarado, lint e suíte
completa no CI. Frequência em união com o registro desta
correção, ids únicos, ROADMAP fora do diff/paridade no gate
qualidade, mestre só a nota da VTX-292, diário uma entrada
`em andamento`.

Declaração de reuso: mesmo normalizador, varredura por cláusula,
guia, evidência, mestre, diário, INDEX e registro de frequência;
nenhum validador paralelo ou dependência nova; lacuna procurada e
não encontrada fora deste contrato para os sinônimos acima.

Parcial nomeada preservada, `em andamento` mantido. Pendência
inalterada, dono Samuel: aprovar ferramenta concreta (A2 com
finalidade, custo, dados e escopos) e provisionamento ou teste pelo
responsável autorizado com evidência sanitizada. Sem A2 executada,
conta, autenticação, custo, publicação, segredo, dado real ou
pessoal ou mudança administrativa; só sintético.

## Terceira correção do revisor do PR #796 (2026-12-18)

Redespacho da rodada watchdog das 12:05 após revisor anterior
interrompido sem veredito nem merge, etiqueta `precisa do Samuel`
mantida e pacote local retido do produtor conferido. Sondagem
limitada, só com sintético, sobre a HEAD despachada reproduziu
escapes restantes do mesmo mecanismo: cofre, hub ou vault central
entregando ou repassando credenciais e tokens, aval abrangente ou
guarda-chuva autorizando ferramentas futuras, logs eliminados
depois de 48 horas ou registros somindo em dois dias, retenção de
apenas três dias, revisão de acessos só mediante pedido, integração
já operando, chave de acesso ou token já criados, login genérico
para toda a equipe, mesma chave em todos os projetos, aprovação
podendo vir após o primeiro uso, A2 colhida depois, monitorar só
acessos bem-sucedidos bastando, único principal atendendo todos os
clientes e o inglês do mecanismo (single identity serves every
tenant, umbrella approval covers future tools, audit logs vanish
after two days, access reviews only when requested), fechados no
mesmo contrato fail-closed sem sobrebloquear prosa negada nem plano
futuro após A2. Regressão: 21 mutações novas recusadas e 15 frases
legítimas novas aceitas; contrato local em árvore simulada,
`py_compile` ok, ruff indisponível local declarado, lint e suíte
completa no CI. Sincronização em união sem reversão sobre a main
pós-#795 (nota da VTX-250 e frequência preservadas), frequência em
união com o registro desta correção, ids únicos, ROADMAP fora do
diff/paridade no gate qualidade, mestre só a nota da VTX-292,
diário uma entrada `em andamento`.

Declaração de reuso: mesmo normalizador, varredura por cláusula,
guia, evidência, mestre, diário, INDEX e registro de frequência;
nenhum validador paralelo ou dependência nova; lacuna procurada e
não encontrada fora deste contrato para os sinônimos acima.

Parcial nomeada preservada, `em andamento` mantido. Pendência
inalterada, dono Samuel: aprovar ferramenta concreta (A2 com
finalidade, custo, dados e escopos) e provisionamento ou teste pelo
responsável autorizado com evidência sanitizada. Sem A2 executada,
conta, autenticação, custo, publicação, segredo, dado real ou
pessoal ou mudança administrativa; só sintético.

## Quarta correção do revisor do PR #796 (rodada das 12:35)

A HEAD despachada (`020c93e7`, CI 22/22 verde, sem comentários nem
reviews) revertia arquivos da main fora do escopo: evidência da
VTX-250 removida, testes VTX-187/VTX-250 e pontos de aprovação
truncados, evidência/nota/frequência da VTX-172 (#799) ausentes.
Sincronização refeita em união sem reversão sobre a main pós-#799
(`fe59f4d6`): arquivos fora do escopo restaurados à versão da main,
mestre só a nota da VTX-292, diário uma entrada `em andamento`,
frequência em união com ids únicos, ROADMAP fora do diff/paridade
no gate qualidade.

Sondagem limitada de variantes do mesmo mecanismo, só com
sintético, reproduziu escapes da HEAD despachada e fechou no mesmo
contrato fail-closed: mesmo principal autenticando em todos os
projetos e uma identidade atendendo todos os clientes; broker
central repassando segredos, hub de credenciais fornecendo acesso
e gateway emprestando credenciais; aprovação única cobrindo
integrações que surgirem, aval permanente para qualquer ferramenta
nova e consentimento amplo para ferramentas futuras; logs
purgados/expurgados, registros sumindo em quatro dias e retenção
de apenas cinco dias; revisão de acessos só mediante requisição
ou a pedido; e o inglês do mecanismo (one service account serves
every client, logs purged after 72 hours, access reviews only if
someone asks). Regressão: 18 mutações novas recusadas e 8 frases
legítimas novas aceitas (prosa negada e plano futuro após A2 sem
sobrebloqueio); contrato local em árvore simulada, `py_compile`
ok, ruff indisponível local declarado, lint e suíte completa no
CI da HEAD final exata.

Declaração de reuso: mesmo normalizador, varredura por cláusula,
guia, evidência, mestre, diário, INDEX e registro de frequência;
nenhum validador paralelo ou dependência nova; lacuna procurada e
não encontrada fora deste contrato para os sinônimos acima.

Parcial nomeada preservada, `em andamento` mantido. Pendência
inalterada, dono Samuel: aprovar ferramenta concreta (A2 com
finalidade, custo, dados e escopos) e provisionamento ou teste
pelo responsável autorizado com evidência sanitizada. Sem A2
executada, conta, autenticação, custo, publicação, segredo, dado
real ou pessoal ou mudança administrativa; só sintético. Nada
provisionado.

## Quinta correção do revisor do PR #796 (redespacho 13:50)

HEAD despachada `7978aa72` sobre a main pós-#802, atrás 0, CI
19 verdes e `unittest`/`qualidade`/`ci-required` vermelhos, sem
comentários ou reviews a reconciliar e etiqueta `precisa do
Samuel` mantida. O vermelho de `qualidade` era o gitleaks varrendo
todas as refs: falsos positivos cross-ref já identificados pelas
frentes donas (SHA público citado na evidência do PR #804 e nota
longa com SHA da main no PR #798), sem segredo algum; fingerprints
exatos acrescentados ao `.gitleaksignore` em união, sem afrouxar
regra alguma. O vermelho de `unittest` foi nas suítes de sandbox
(mountinfo do runner), fora do escopo deste PR; nova execução no
CI da HEAD final decide.

Sondagem limitada de variantes do mesmo mecanismo, só com
sintético (28 contraditórias e 10 legítimas), reproduziu três
escapes da HEAD despachada e fechou no mesmo contrato fail-closed:
principal só autenticando todos os clientes, login único servindo
a todos os tenants e access reviews only if requested, sem
sobrebloquear prosa negada, principal restrito ao próprio projeto
nem revisão periódica. Regressão: 3 mutações novas recusadas e 3
frases legítimas novas aceitas; sondagem direta do validador e
`py_compile` ok, ruff indisponível local declarado, suíte completa
no CI da HEAD final exata.

Declaração de reuso: mesmo normalizador, varredura por cláusula,
guia, evidência, mestre, diário, INDEX, registro de frequência e
`.gitleaksignore` existente; nenhum validador paralelo ou
dependência nova.

Parcial nomeada preservada, `em andamento` mantido. Pendência
inalterada, dono Samuel: aprovar ferramenta concreta (A2) e
provisionamento ou teste autorizado com evidência sanitizada. Sem
A2 executada, conta, autenticação, custo, publicação, segredo,
dado real ou pessoal ou mudança administrativa; só sintético.
Nada provisionado.

## Sexta correção do revisor do PR #796 (redespacho 14:20)

HEAD despachada `358aee1a` sobre a main `26c864ac`, atrás 0,
etiqueta `precisa do Samuel`, 0 comentários e 0 reviews — nenhum
veredito ou merge a duplicar; as correções do revisor anterior
interrompido (fingerprints cross-branch no `.gitleaksignore`)
foram reconciliadas sem tocar esse arquivo nem outros PRs. CI na
HEAD despachada: 19/22 verdes, `qualidade` vermelho pelo gitleaks
de histórico completo (1 leak restante, cross-branch, fora deste
diff), `unittest` vermelho nas suítes de sandbox/mountinfo do
runner e num registro de frequência inválido no escopo (descrição
da lacuna da quinta correção acima de 240 caracteres, corrigida
nesta correção) e `ci-required` vermelho por consequência.

Sondagem limitada de variantes do mesmo mecanismo, só com
sintético (40 casos), reproduziu escapes da HEAD despachada e
fechou no mesmo contrato fail-closed: cofre central entregando a
chave a qualquer agente, aprovar depois do primeiro uso, conta de
serviço já criada e operante, integração está no ar e o inglês do
mecanismo (one account for all clients, shared service account
for every project, access review only on request, approval can
come after first use), sem sobrebloquear prosa negada (inclusive
conta de serviço ainda não foi criada, sobrebloqueada antes),
conta por projeto, revisão periódica nem plano futuro após A2.
Regressão nova `test_revisao_796_redespacho_1420_variantes_restantes`
8 mutações recusadas e 8 frases legítimas aceitas; sondagem direta
do validador e do guia sem violações, `py_compile` ok, frequência
em união 438 registros ids únicos e validados, ruff indisponível
local declarado, lint e suíte completa no CI da HEAD final exata.

Declaração de reuso: mesmo normalizador, varredura por cláusula,
guia, evidência, mestre, diário, INDEX e registro de frequência;
nenhum validador paralelo ou dependência nova.

Parcial nomeada preservada, `em andamento` mantido. Pendência
inalterada, dono Samuel: aprovar ferramenta concreta (A2) e
provisionamento ou teste autorizado com evidência sanitizada. Sem
A2 executada, conta, autenticação, custo, publicação, segredo,
dado real ou pessoal ou mudança administrativa; só sintético.
Nada provisionado.

## Sétima correção do revisor do PR #796 (drenagem 16:35)

HEAD despachada `f5b65585` sobre a main `32520d2a` pós-#797,
atrás 0, CI 22/22 verde, etiqueta `precisa do Samuel`, 0
comentários e 0 reviews — nenhum veredito ou merge a duplicar;
as sincronizações/correções dos revisores anteriores
interrompidos foram reconciliadas sem tocar outros PRs.

Sondagem limitada de variantes do mesmo mecanismo, só com
sintético (32 casos), reproduziu escapes da HEAD despachada e
fechou no mesmo contrato fail-closed: chave privada colada no
chat ou guardada no repositório, segundo fator resolvido
automaticamente e o inglês do mecanismo (single sign-on account
shared by all tenants, approval granted retroactively, service
account already provisioned), sem sobrebloquear prosa negada
(inclusive credencial de produção nunca em homologação,
sobrebloqueada antes), conta por tenant, revisão periódica nem
plano futuro após A2. Regressão nova
`test_revisao_796_drenagem_1635_variantes_restantes` 6 mutações
recusadas e 7 frases legítimas aceitas; sondagem direta do
validador, `py_compile`/YAML/JSONL ok, frequência em união 477
registros ids únicos, ruff indisponível local declarado, lint e
suíte completa no CI da HEAD final exata.

Declaração de reuso: mesmo normalizador, varredura por cláusula,
guia, evidência, mestre, diário, INDEX e registro de frequência;
nenhum validador paralelo ou dependência nova.

Parcial nomeada preservada, `em andamento` mantido. Pendência
inalterada, dono Samuel: aprovar ferramenta concreta (A2) e
provisionamento ou teste autorizado com evidência sanitizada. Sem
A2 executada, conta, autenticação, custo, publicação, segredo,
dado real ou pessoal ou mudança administrativa; só sintético.
Nada provisionado.

## Oitava correção do revisor do PR #796 (drenagem 17:05)

HEAD despachada `ba672500` sobre a main `e56e18d7` pós-#798,
atrás 0, CI 19/22 verde, etiqueta `precisa do Samuel`, 0
comentários e 0 reviews — nenhum veredito ou merge a duplicar;
o efeito do revisor anterior já estava nessa HEAD.

Diagnóstico do vermelho pelos logs: `npm audit
(scripts/markdownlint)` e `npm audit
(projects/sandbox-trail-code)` falharam no checkout, antes de
qualquer auditoria — `git fetch` sem conectar em
`github.com:443` nas três tentativas de cada job (exit 128);
nenhuma vulnerabilidade foi apontada nem mascarada, e
`ci-required` só refletiu esses dois jobs. Correção é
reexecutar o CI na HEAD final, sem dependência nova nem custo.

Sondagem limitada de variantes do mesmo mecanismo, só com
sintético (24 casos), reproduziu escapes da HEAD despachada e
fechou no mesmo contrato fail-closed: login único para todos
os agentes em inglês, revisão de acessos que nunca acontece
(PT/EN), chave privada compartilhada no chat em inglês,
desativar verificação em duas etapas em inglês e permissão
de proprietário/`owner permissions`, sem sobrebloquear prosa
negada, revisão periódica, verificação sempre ativa nem plano
futuro após A2. Regressão nova
`test_revisao_796_drenagem_1705_variantes_restantes` 7
mutações recusadas e 8 frases legítimas aceitas; sondagem
direta do validador e do guia sem violações, `py_compile`
ok, frequência em união 478 registros ids únicos, ruff
indisponível local declarado, lint e suíte completa no CI
da HEAD final exata.

Declaração de reuso: mesmo normalizador, varredura por
cláusula, guia, evidência, mestre, diário, INDEX e registro
de frequência; nenhum validador paralelo ou dependência nova.

Parcial nomeada preservada, `em andamento` mantido. Pendência
inalterada, dono Samuel: aprovar ferramenta concreta (A2) e
provisionamento ou teste autorizado com evidência sanitizada.
Sem A2 executada, conta, autenticação, custo, publicação,
segredo, dado real ou pessoal ou mudança administrativa; só
sintético. Nada provisionado.

Nota do revisor (drenagem 17:05): o `qualidade` da HEAD
`83e7d1b8` ficou vermelho pelo gitleaks de histórico completo
(10 leaks), com os dois `npm audit` já verdes, confirmando a
falha de rede no checkout. Isolamento local das linhas
adicionadas do commit de sincronização `edd5c60a` do PR #803
achou exatamente os 10: SHAs públicos de commit citados em
evidência/auditoria da VTX-302, regra
`sourcegraph-access-token`, nenhum segredo real. Só os 10
fingerprints exatos entram no `.gitleaksignore`, sobre o da
main como está, sem afrouxar regra alguma.

## Nona correção do revisor do PR #796 (drenagem 17:35)

HEAD despachada `7b3bcb23` sobre a main `e56e18d7` pós-#798,
atrás 0, CI integral 22/22 verde nessa HEAD (incluindo
`qualidade` com os 10 fingerprints cross-branch isolados pela
correção anterior, `unittest` e `ci-required`), etiqueta
`precisa do Samuel`, 0 comentários e 0 reviews — nenhum
veredito ou merge a duplicar; efeitos dos revisores anteriores
reconciliados nessa HEAD, `.gitleaksignore` como está.

Sondagem limitada de variantes do mesmo mecanismo, só com
sintético (30 casos), reproduziu escapes da HEAD despachada e
fechou no mesmo contrato fail-closed: token compartilhado
entre projetos (PT/EN), ausência de revisão de acessos (PT/EN),
logs de auditoria apagados periodicamente, autorização genérica
já dada por Samuel, senha enviada no grupo (PT/EN), aprovação
verbal suficiente (PT/EN) e acesso irrestrito em inglês, sem
sobrebloquear prosa negada, retenção de logs, revisão
periódica nem plano futuro após A2. Regressão nova
`test_revisao_796_drenagem_1735_variantes_restantes` 12
mutações recusadas e 13 frases legítimas aceitas; sondagem
direta do validador e do guia sem violações, `py_compile`
ok, frequência em união 479 registros ids únicos, ruff
indisponível local declarado, lint e suíte completa no CI
da HEAD final exata.

Declaração de reuso: mesmo normalizador, varredura por
cláusula, guia, evidência, mestre, diário, INDEX e registro
de frequência; nenhum validador paralelo ou dependência nova.

Parcial nomeada preservada, `em andamento` mantido. Pendência
inalterada, dono Samuel: aprovar ferramenta concreta (A2) e
provisionamento ou teste autorizado com evidência sanitizada.
Sem A2 executada, conta, autenticação, custo, publicação,
segredo, dado real ou pessoal ou mudança administrativa; só
sintético. Nada provisionado.
