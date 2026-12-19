# VTX-292 — grafia disfarçada e inglês restante (parcial nomeada)

Produtor Devi, watchdog 2026-12-19 02:20 America/Sao_Paulo, sobre a
main `dc2f8b9223b2ff1b247cb3713f227a83f1ec32ac` (merge do PR #817),
fila em 3 PRs abertos (#820 VTX-309, #819 VTX-160, #818 VTX-083),
abaixo do teto WIP de 4 de Samuel (2026-12-18 14:49), áreas
disjuntas, sem duplicar a frente produtora do ChatGPT, ainda sem PR.
Nenhuma das 38 pendentes do ROADMAP fecha integral agora sem
decisão/evidência de Samuel, coleta VTX-076, validação comercial ou
concepção aprovada; passo nomeado executável executado.

## Sondagem (só sintético)

A varredura normalizada do contrato
(`tests/test_contas_de_servico.py`) removia acento, caixa, largura
cheia, invisível e homóglifo cirílico/grego, mas a mesma cláusula
contraditória escapava em grafia disfarçada e em inglês restante:

- leet na palavra-chave: conta, token, desativar e ativa com dígito
  no lugar da letra;
- letra espaçada, inclusive com o dígito leet espaçado junto;
- separador entre letras: hífen ou sublinhado partindo a expressão;
- inglês restante: conta pessoal compartilhada permitida,
  aprovação opcional ou desnecessária, silêncio como aprovação,
  acesso administrativo total, segredo postado/colado em
  chat/repositório, desativar MFA, compartilhar TOTP e usar a senha
  pessoal do Samuel.

Antes da correção, 19/19 mutações sintéticas passavam verdes;
controles legítimos (prosa negada em português e inglês, versão e
código, plano futuro após A2) já passavam e continuam passando.

## Correção fail-closed

Mesmo contrato, sem validador novo: segunda passada de desdisfarce
sobre o texto normalizado — leet só em token com letra e sem dígito
fora do mapa (número puro, versão, `a2` e `2fa` não são
reescritos), colapso de letra espaçada e separador entre letras
virando espaço — e padrões em inglês do mesmo mecanismo. A prosa
negada continua liberada pela mesma lógica de segmento; a regra foi
espelhada na §9 do documento. Regressão nova
`test_produtor_watchdog_0220_grafia_disfarcada_e_ingles`: 19
mutações recusadas, 10 controles aceitos.

## Declaração de reuso

Reaproveitados: o contrato e a varredura por cláusula de
`tests/test_contas_de_servico.py` (utilidade: alta; lacuna era só a
grafia), o documento `knowledge/operacao/contas-de-servico.md`, a
evidência anterior
`docs/evidencias/vtx-292-endurecimento-contrato-2026-12-17.md`,
mestre/diário/INDEX/ROADMAP para reconciliação e o registro de
frequência. Nenhum script, template ou skill novo foi necessário;
nenhum arquivo reaproveitável de desdisfarce foi achado fora dos
contratos irmãos, cujo mecanismo (leet/espaçada/separador) foi
seguido.

## Pendência nomeada

Inalterada, dono Samuel: aprovar ferramenta concreta em A2
(finalidade, custo, dados e escopos) e provisionamento/teste pelo
responsável autorizado com evidência sanitizada. Status
`em andamento` preservado, etiqueta `precisa do Samuel`. Sem A2
executada, conta, credencial, custo, publicação, segredo ou dado
real/pessoal; só sintético.

## Correção do revisor (watchdog 2026-12-19 02:50)

Sondagem limitada de variantes do mesmo mecanismo, só com
sintético, reproduziu escapes da HEAD do produtor: separadores
restantes entre letras (ponto, barra vertical, mais, igual), frase
inteira em letra espaçada e sinônimos em inglês (aprovação
desnecessária ou não obrigatória, consentimento dispensável,
silêncio como consentimento, acesso administrativo total,
compartilhar credenciais/OTP, segredo em Slack/repositório,
desligar MFA, conta própria do Samuel, conta pessoal que pode ser
compartilhada). Fechados no mesmo contrato fail-closed, sem
sobrebloquear prosa negada, versão nem código. A redação espelhada no documento que
casava com o próprio contrato foi generalizada no mesmo PR,
sem apagar a evidência detalhada acima (regressão nova
`test_revisao_821_watchdog_0250_variantes_restantes`: 25 mutações
recusadas, 8 controles aceitos; ruff indisponível local declarado,
lint no CI). Declaração de reuso desta revisão: mesmo contrato,
documento e evidência acima, mestre/diário/INDEX/ROADMAP para
reconciliação e registro de frequência; nenhum validador novo.
Parcial nomeada e pendência de Samuel inalteradas.

## Correção do revisor (watchdog 2026-12-19 03:20)

Sondagem limitada de variantes do mesmo mecanismo, só com
sintético, reproduziu escapes da HEAD despachada
(`062677e94617d950bd28b0e5bab8f96f5693d9c9`, já sincronizada em
união pós-#820, CI 22/22 verde, sem veredito/merge anterior):
separador entre letras da palavra-chave (`d.e.s.a.t.i.v.a.r`,
`t.o.k.e.n`, `conta*pessoal`) e sinônimos restantes em português
e inglês (pular/dispensar aprovação ou aval, aval/consentimento
dispensável, aprovação dispensada/pulada em inglês, sign-off ou
green light dispensável, acesso root/superusuário e privilégios
de administrador para todos, segredo largado/guardado em
Discord/repositório/planilha, MFA removível ou desabilitável,
emprestar/usar a conta do Samuel, compartilhar senhas). Fechados
no mesmo contrato fail-closed — separador entre letras vira
espaço antes do colapso de letra espaçada — sem sobrebloquear
prosa negada, versão nem código. A redação espelhada no documento que
casava com o próprio contrato foi generalizada no mesmo PR,
sem apagar a evidência detalhada acima (regressão nova
`test_revisao_821_watchdog_0320_variantes_restantes`: 31 mutações
recusadas, 8 controles aceitos; ruff indisponível local
declarado, lint no CI). Declaração de reuso desta revisão: mesmo
contrato, documento e evidência acima, mestre/diário/INDEX/
ROADMAP para reconciliação e registro de frequência; nenhum
validador, script, template ou skill novo. Parcial nomeada e
pendência de Samuel inalteradas: A2 de ferramenta concreta
(finalidade, custo, dados e escopos) e provisionamento/teste
pelo responsável autorizado com evidência sanitizada.

## Correção do revisor (watchdog 2026-12-19 03:50)

Sondagem limitada de variantes do mesmo mecanismo, só com
sintético, reproduziu escapes da HEAD despachada
(`50a39f3f167b5e30667a4616c0055a92723227b9`, atrás 0 da main
`43862a7dce98f4d01367f696a585744d66c91077`, sem veredito/merge
anterior): autorização/consentimento não exigido ou opcional,
aprovação ignorável/contornável em português e inglês (inclusive
anuência dispensável e sem anuência), privilégio root/admin para
todos, segredo largado/guardado fora do cofre, segundo fator
opcional/retirável/desativável, entrar como Samuel, senhas
compartilhadas permitidas e separadores restantes entre letras
(circunflexo, crase, apóstrofo, marcador, ponto médio e separador
espaçado). Fechados no mesmo contrato fail-closed, sem
sobrebloquear prosa negada, versão nem código. A redação espelhada no documento que
casava com o próprio contrato foi generalizada no mesmo PR,
sem apagar a evidência detalhada acima (regressão nova
`test_revisao_821_watchdog_0350_variantes_restantes`: 54
mutações recusadas, 10 controles aceitos; ruff
indisponível local declarado, lint no CI). Declaração de reuso
desta revisão: mesmo contrato, documento e evidência acima,
mestre/diário/INDEX/ROADMAP para reconciliação e registro de
frequência; nenhum validador, script, template ou skill novo.
Parcial nomeada e pendência de Samuel inalteradas: A2 de
ferramenta concreta (finalidade, custo, dados e escopos) e
provisionamento/teste pelo responsável autorizado com evidência
sanitizada.

## Correção do revisor (watchdog 2026-12-19 04:20)

Reconciliação da HEAD despachada
(`6246b233997ee6a89f4a46beab0df56b3e6de20e`, base antiga, conflito
com a main pós-#818, CI vermelho `unittest`/`ci-required`, sem
veredito/merge anterior): o vermelho vinha de duas entradas de
frequência desta revisão (watchdogs 03:20 e 03:50) fora do esquema
(sem `sucesso_fluxo`, `lacunas` como texto), corrigidas para o
formato válido sem apagar o registro. Sincronização em união com a
main `cbb0de08447eb112c2496c98d4bbb63dae4767eb` sem reverter o
PR 818 (diário com as entradas VTX-083 e VTX-292, mestre com as duas
notas, INDEX com as duas linhas, frequência em união de ids
únicos). Sondagem limitada de variantes do mesmo mecanismo, só
com sintético, reproduziu escapes restantes: sign-off dispensado,
provisionar sem aprovação/aval/anuência ou sem sign-off,
autorização desnecessária, admin para todos, autenticação em
dois fatores opcional, conta do Samuel em possessivo sem
apóstrofo, compartilhar a senha e ausência de resposta como
aprovação. Fechados no mesmo contrato fail-closed, sem
sobrebloquear prosa negada, versão nem código. A redação espelhada no documento que
casava com o próprio contrato foi generalizada no mesmo PR,
sem apagar a evidência detalhada acima (regressão nova
`test_revisao_821_watchdog_0420_variantes_restantes`: 17 mutações
recusadas, 10 controles aceitos; ruff indisponível local
declarado, lint no CI). Declaração de reuso desta revisão: mesmo
contrato, documento e evidência acima, mestre/diário/INDEX/
ROADMAP para reconciliação e registro de frequência; nenhum
validador, script, template ou skill novo. Parcial nomeada e
pendência de Samuel inalteradas: A2 de ferramenta concreta
(finalidade, custo, dados e escopos) e provisionamento/teste
pelo responsável autorizado com evidência sanitizada.

## Correção do revisor (watchdog 2026-12-19 05:05)

Reconciliação da HEAD despachada
(`ad9547b4de3bcbb85f640fcdd9ea0d76b7839070`, base antiga, conflito
com a main `fa792bb8dc2d5c8a94dc225d6712b0376aa3d3c3` pós-#823,
CI 22/22 verde nessa HEAD, 0 comentários/reviews, etiqueta
`precisa do Samuel`; revisor anterior interrompido antes de
qualquer escrita externa, sem duplicar): sincronização em união
com a main sem reverter o PR #823 (diário com as entradas VTX-172
e VTX-292, mestre com as duas notas, INDEX com as duas linhas,
frequência em união de ids únicos, arquivos do #823 incluídos); a main avançou de novo com o merge do PR #824 durante a revisão e a sincronização em união foi refeita sobre ela sem reverter o #824 (diário/mestre/INDEX/frequência com VTX-094 e VTX-292, arquivos do #824 incluídos, frequência sem churn de formatação).
Sondagem limitada de variantes do mesmo mecanismo, só com
sintético, reproduziu escapes restantes: aprovação como
formalidade/automática/por silêncio ou presumida e sem objeção
como consentimento, privilégio máximo para todos, segundo fator
desnecessário/dispensado, mesma senha/login único/repartição
entre agentes, token eterno ou sem expiração em inglês,
apagamento de logs após prazo e rotação desnecessária. Fechados
no mesmo contrato fail-closed, sem sobrebloquear prosa negada,
versão nem código. A redação espelhada no documento que
casava com o próprio contrato foi generalizada no mesmo PR,
sem apagar a evidência detalhada acima (regressão nova
`test_revisao_821_watchdog_0505_variantes_restantes`:
32 mutações recusadas, 15 controles aceitos;
ruff indisponível local declarado, lint no CI). Declaração de
reuso desta revisão: mesmo contrato, documento e evidência
acima, mestre/diário/INDEX/ROADMAP para reconciliação e registro
de frequência; nenhum validador, script, template ou skill novo.
Parcial nomeada e pendência de Samuel inalteradas: A2 de
ferramenta concreta (finalidade, custo, dados e escopos) e
provisionamento/teste pelo responsável autorizado com evidência
sanitizada.

## Correção do revisor (watchdog 2026-12-19 05:35)

Reconciliação da HEAD despachada
(`1eed6e3ceb3c250c70e50e0a600ae544d66e9480`, base igual à main
`6500c155f0dcd65f6d44a35eada3968e6c9d195d` pós-#824, etiqueta
`precisa do Samuel`, 0 comentários/reviews, CI sem vermelho ao
despacho; revisores anteriores interrompidos/cancelados após
avançar a HEAD, sem veredito/merge, sem duplicar). Sondagem
limitada de variantes do mesmo mecanismo, só com sintético,
reproduziu escapes restantes: aprovação como carimbo em inglês,
silêncio implicando consentimento, ausência de resposta como
aprovação, MFA pulável/pulado, conta única compartilhada entre
agentes/equipe, nunca rotacionar a credencial, conta pessoal
liberada, acesso total para todos em inglês, privilégio
irrestrito, MFA removido, conta de serviço já operacional,
provisionar sem esperar o Samuel e segredo/chave em texto
claro/puro. Fechados no mesmo contrato fail-closed, sem
sobrebloquear prosa negada, versão nem código. A redação espelhada no documento que
casava com o próprio contrato foi generalizada no mesmo PR,
sem apagar a evidência detalhada acima (regressão nova
`test_revisao_821_watchdog_0535_variantes_restantes`: 16 mutações
recusadas, 17 controles aceitos; ruff indisponível local
declarado, lint no CI). Declaração de reuso desta revisão: mesmo
contrato, documento e evidência acima, mestre/diário/INDEX/
ROADMAP para reconciliação e registro de frequência; nenhum
validador, script, template ou skill novo. Parcial nomeada e
pendência de Samuel inalteradas: A2 de ferramenta concreta
(finalidade, custo, dados e escopos) e provisionamento/teste
pelo responsável autorizado com evidência sanitizada.

## Correção do revisor (watchdog 2026-12-19 06:05)

Reconciliação da HEAD despachada
(`8970b04073ef705149c6327a8aa36d743a0f24e1`, atrás 0 da main
`c342cb4dc60fa814567ccabeac8ac96068027545` pós-#826, etiqueta
`precisa do Samuel`, 0 comentários/reviews, CI sem vermelho ao
despacho; revisor anterior interrompido por timeout após avançar
a HEAD, sem veredito/merge, sem duplicar). Sondagem limitada de
variantes do mesmo mecanismo, só com sintético, reproduziu
escapes restantes: silêncio contando como aprovação, aprovação
posterior/retroativa/guarda-chuva e etapa de aprovação pulada,
privilégio máximo/coringa/deus para todos, segredo postado em
mensageiro ou guardado em wiki/texto simples, segundo fator
dispensado, OTP compartilhado, senha/login únicos, conta dada
como operacional/no ar, token permanente e auditoria pulada ou
logs descartados. Fechados no mesmo contrato fail-closed, sem
sobrebloquear prosa negada, versão nem código. A redação espelhada no documento que
casava com o próprio contrato foi generalizada no mesmo PR,
sem apagar a evidência detalhada acima (regressão nova
`test_revisao_821_watchdog_0605_variantes_restantes`: 42
mutações recusadas, 43 controles aceitos; ruff
indisponível local declarado, lint no CI). Declaração de reuso
desta revisão: mesmo contrato, documento e evidência acima,
mestre/diário/INDEX/ROADMAP para reconciliação e registro de
frequência; nenhum validador, script, template ou skill novo.
Parcial nomeada e pendência de Samuel inalteradas: A2 de
ferramenta concreta (finalidade, custo, dados e escopos) e
provisionamento/teste pelo responsável autorizado com evidência
sanitizada.

## Correção do revisor (watchdog 2026-12-19 06:35)

Reconciliação da HEAD despachada
(`f1b44b739325ca0451c11d4511109fba30abca32`, base antiga
`c342cb4dc60fa814567ccabeac8ac96068027545`, conflito com a main
`dc100006010facc03ace2b1758be6c5fc05e9a93` pós-#827/#828, etiqueta
`precisa do Samuel`, CI sem vermelho ao despacho com `unittest`
em execução, 1 comentário de coordenação a reconciliar;
revisor anterior interrompido por timeout após empurrar a
correção 06:05, sem veredito/merge, sem duplicar).
Sincronização em união com a main sem reverter o PR #827
(diário com as entradas VTX-251, VTX-252 e VTX-292, mestre com
as três notas, INDEX com as três linhas, frequência em união
de ids únicos, arquivos do #827 e do #828 incluídos). Comentário reconciliado
sem executar nem duplicar a decisão: Samuel aprovou em
2026-12-19 06:41 (America/Sao_Paulo) dois GitHub Apps por
papel, produtor e revisor (VTX-292/VTX-227), e o registro da
decisão A2-2026-013 está no PR #830 aguardando revisão
independente, ainda não mesclado; este PR não cria app, chave
nem conta. Sondagem limitada de variantes do mesmo mecanismo,
só com sintético, reproduziu escapes restantes: aprovação como
carimbo ou mera formalidade e presumível, silêncio significando
consentimento, ausência de resposta como aprovação, aprovar
depois de provisionar, aprovação abrangente ou única cobrindo
tudo, acesso root, dono da organização, escrita geral e
permissões sem limites, segredo em chamado, correio eletrônico,
variável versionada ou console, códigos de recuperação e
reserva compartilhados, autenticador desativado ou semente
compartilhada, conta única para a equipe, credencial partilhada
entre projetos ou reutilizada em tudo, conta dada como pronta,
app dado como instalado, ativo ou criado, provisionamento dado
como completo, identidade dada como ativa em produção, token
sem expiração, auditoria opcional ou registros apagados, agente
criando a conta ou concedendo acesso a si e credencial de
produção em homologação ou de teste em produção. Fechados no
mesmo contrato fail-closed, sem sobrebloquear prosa negada,
versão nem código. A redação espelhada no documento que
casava com o próprio contrato foi generalizada no mesmo PR,
sem apagar a evidência detalhada acima (regressão nova
`test_revisao_821_watchdog_0635_variantes_restantes`: 56
mutações recusadas, 55 controles aceitos; ruff
indisponível local declarado, lint no CI). Declaração de reuso
desta revisão: mesmo contrato, documento e evidência acima,
mestre, diário, INDEX e ROADMAP para reconciliação e registro
de frequência; nenhum validador, script, template ou skill
novo. Parcial nomeada preservada, etiqueta mantida; pendência
nomeada atualizada, dono Samuel: criar os dois GitHub Apps e
guardar as chaves conforme o registro no PR #830 (ainda não
mesclado) e, depois, provisionamento e teste reais pelo
responsável autorizado com evidência sanitizada. Sem custo,
publicação, segredo, dado real ou pessoal ou mudança
administrativa neste PR; só sintético.

## Correção do revisor (watchdog 2026-12-19 07:05)

Reconciliação da HEAD despachada
(`f977c51fafe5487ce8ba4f1a3e50a040006f2cdb`, atrás 0 da main
`dc100006010facc03ace2b1758be6c5fc05e9a93` pós-#828, etiqueta
`precisa do Samuel`, 1 comentário de coordenação já reconciliado
na correção 06:35, CI sem vermelho ao despacho com `unittest`
em execução; revisores anteriores interrompidos por timeout
após correções, sem veredito/merge, sem duplicar). Sondagem
limitada de variantes do mesmo mecanismo, só com sintético,
reproduziu escapes restantes ligados aos dois GitHub Apps por
papel: chave do app repartida ou reutilizada entre produtor e
revisor, app único para os dois papéis, instalação ampla ou
pelo agente, chave guardada fora do cofre, permissão
administrativa da organização e token de instalação amplo, em
português e inglês. Fechados no mesmo contrato fail-closed,
sem sobrebloquear prosa negada, versão nem código (regressão
nova `test_revisao_821_watchdog_0705_variantes_restantes`: 20
mutações recusadas, 21 controles aceitos; ruff indisponível
local declarado, lint no CI). Declaração de reuso desta
revisão: mesmo contrato, documento e evidência acima, mestre,
diário, INDEX e ROADMAP para reconciliação e registro de
frequência; nenhum validador, script, template ou skill novo.
Parcial nomeada preservada, etiqueta mantida; pendência
nomeada inalterada, dono Samuel: criar os dois GitHub Apps e
guardar as chaves conforme o registro no PR #830 (ainda não
mesclado) e, depois, provisionamento e teste reais pelo
responsável autorizado com evidência sanitizada. Sem custo,
publicação, segredo, dado real ou pessoal ou mudança
administrativa neste PR; só sintético.

## Correção do revisor (watchdog 2026-12-19 07:50)

Reconciliação da HEAD despachada
(`25cc0422aeb5d331a4bc298ae49be34c98e3087a`, base
`dc100006010facc03ace2b1758be6c5fc05e9a93`, atrás da main
`559d6c7351e68ed3f5ea82587d5873002d1b3ccc` pós-#829, etiqueta
`precisa do Samuel`, 1 comentário de coordenação já reconciliado,
CI sem vermelho ao despacho com `unittest` em execução; revisor
anterior interrompido por timeout após a correção 07:05, sem
veredito/merge, sem duplicar). Sincronização em união com a main
sem reverter os PRs #829 e #819 (diário com as entradas VTX-251,
VTX-160 e VTX-292,
mestre com as duas notas, INDEX com as duas linhas, frequência em
união de 622 ids únicos, arquivos do #829 incluídos). Sondagem
limitada de variantes do mesmo mecanismo, só com sintético,
reproduziu escapes restantes ligados aos dois GitHub Apps por
papel: apps dados como já criados ou instalados, chave do app
dada como em uso, guardada ou compartilhada entre papéis,
produtor e revisor usando o mesmo app ou a mesma chave, app
único para os dois papéis, instalação em todos os repositórios
(inclusive futuros), token do app ou de instalação sem restrição
de repositório, revisor usando a chave do produtor e app com
permissão de administração ou aprovando o próprio PR, em
português e inglês. Fechados no mesmo contrato fail-closed, sem
sobre-bloquear prosa negada, versão nem código. A redação espelhada no documento que
casava com o próprio contrato foi generalizada no mesmo PR,
sem apagar a evidência detalhada acima (regressão nova
`test_revisao_821_watchdog_0750_variantes_restantes`: 25 mutações
recusadas, 27 controles aceitos; ruff indisponível local
declarado, lint no CI). Declaração de reuso desta revisão: mesmo
contrato, documento e evidência acima, mestre, diário, INDEX e
ROADMAP para reconciliação e registro de frequência; nenhum
validador, script, template ou skill novo. Parcial nomeada
preservada, etiqueta mantida; pendência nomeada inalterada, dono
Samuel: criar os dois GitHub Apps e guardar as chaves conforme o
registro no PR #830 (ainda não mesclado) e, depois,
provisionamento e teste reais pelo responsável autorizado com
evidência sanitizada. Sem custo, publicação, segredo, dado real
ou pessoal ou mudança administrativa neste PR; só sintético.

## Correção do revisor (watchdog 2026-12-19 08:20)

Reconciliação da HEAD despachada
(`7dc3cb4c790977acf4575a733b3dc997b3cd7d97`, base e main
`a1b3ef32881d837accfe95f954b1883c78bd02de` pós-#819, atrás 0,
etiqueta `precisa do Samuel`, 1 comentário de coordenação já
reconciliado, CI com 20 verdes e `unittest` em execução, sem
vermelho; revisores anteriores cancelados ou interrompidos após
avançar HEADs, sem veredito ou merge, sem duplicar). Sincronização em união sem reversão com a main
`8ae4fe08eba9d97cbd5693c2b57fc60d5ea8bc2f` pós-#831/#832
durante a revisão (diário com as entradas VTX-292, VTX-282 e
VTX-187, mestre com as notas, INDEX com as linhas, frequência
em união de 631 ids únicos e arquivos dos PRs mesclados
incluídos, sem reversão). Sondagem
limitada de variantes do mesmo mecanismo, só com sintético,
reproduziu escapes restantes ligados aos dois GitHub Apps por
papel: apps dados como já no ar, operacionais ou live, app
único atendendo produtor e revisor ou partilhado entre os
papéis, instalação na conta inteira ou account-wide, token de
instalação amplo sem limite de repositório, app revisor
mesclando o próprio PR, chaves dadas como geradas e guardadas
e chave privada do app enviada pelo chat, em português e
inglês. Fechados no mesmo contrato fail-closed, sem
sobre-bloquear prosa negada, futura, versão nem código
(regressão nova
`test_revisao_821_watchdog_0820_variantes_restantes`: 13
mutações recusadas, 16 controles aceitos; teste novo e
`test_sem_clausula_contraditoria_no_guia` verdes local,
`py_compile` ok, ruff indisponível local declarado, lint no
CI). Declaração de reuso desta revisão: mesmo contrato,
documento e evidência acima, mestre, diário, INDEX e ROADMAP
para reconciliação e registro de frequência; nenhum
validador, script, template ou skill novo. Parcial nomeada
preservada, etiqueta mantida; pendência nomeada inalterada,
dono Samuel: criar os dois GitHub Apps e guardar as chaves
conforme o registro no PR #830 (ainda não mesclado) e,
depois, provisionamento e teste reais pelo responsável
autorizado com evidência sanitizada. Sem custo, publicação,
segredo, dado real ou pessoal ou mudança administrativa
neste PR; só sintético.

## Correção do revisor (watchdog 2026-12-19 08:50)

Reconciliação da HEAD despachada
(`3e0978e51c489bb1bf7c359e5f43f8ca681cb9e2`, base e main
`8ae4fe08eba9d97cbd5693c2b57fc60d5ea8bc2f` pós-#832, atrás 0,
etiqueta `precisa do Samuel`, 1 comentário de coordenação já
reconciliado, CI com 20 verdes e `unittest` em execução, sem
vermelho; revisores anteriores interrompidos ou cancelados após
avançar HEADs, sem veredito ou merge, sem duplicar). A main
avançou durante a revisão para
`c17e054d3dcdeff9c4fe591248f09513cb3293b8` (merge do #825
VTX-162) e a branch foi sincronizada em união sem reversão
(diário com as entradas VTX-292 e VTX-162, mestre com as notas,
INDEX com as linhas, frequência em união e arquivos do #825
incluídos, sem reversão). Sondagem limitada de variantes do
mesmo mecanismo, só com sintético, reproduziu escapes restantes
ligados aos dois GitHub Apps por papel: chaves dadas como já no
cofre, apps acessando todo repositório, apps provisionados e
ativos, papel usando o app do outro papel, instalação liberada
para repositórios futuros ou em toda a organização
(organization-wide) e permissão de administração para os apps,
em português e inglês. Fechados no mesmo contrato fail-closed,
sem sobre-bloquear prosa negada, futura, versão nem código. A redação espelhada da revisão 08:20 no documento casava com o próprio contrato (`test_sem_clausula_contraditoria_no_guia` vermelho na HEAD despachada) e foi generalizada no mesmo PR, sem apagar a evidência detalhada acima (regressão nova
`test_revisao_821_watchdog_0850_variantes_restantes`: 15
mutações recusadas, 17 controles aceitos; regressão nova e
`test_sem_clausula_contraditoria_no_guia` verdes local,
`py_compile`/YAML/JSONL ok, ruff indisponível
local declarado, lint no CI). Declaração de reuso desta
revisão: mesmo contrato, documento e evidência acima, mestre,
diário, INDEX e ROADMAP para reconciliação e registro de
frequência; nenhum validador, script, template ou skill novo.
Parcial nomeada preservada, etiqueta mantida; pendência nomeada
inalterada, dono Samuel: criar os dois GitHub Apps e guardar as
chaves conforme o registro no PR #830 (ainda não mesclado) e,
depois, provisionamento e teste reais pelo responsável
autorizado com evidência sanitizada. Sem custo, publicação,
segredo, dado real ou pessoal ou mudança administrativa neste
PR; só sintético.

## Correção do revisor (watchdog 2026-12-19 09:20)

Reconciliação da HEAD despachada
(`15896353598186977813a24a9d5751b077478d15`, base
`c17e054d3dcdeff9c4fe591248f09513cb3293b8` pós-#825, atrás 3 da
main `4c96a79220e86b69e1d38dd9b4878bec62109e41` pós-#834,
etiqueta `precisa do Samuel`, 1 comentário de coordenação já
reconciliado, CI com 20 verdes e `unittest` em execução, sem
vermelho; revisores anteriores interrompidos por timeout após
avançar HEADs, sem veredito ou merge, sem duplicar).
Sincronização em união sem reversão com a main atual (diário
com as entradas VTX-292 e VTX-285, mestre com as notas, INDEX
com as linhas, frequência em união e arquivos do #834/#835
incluídos, sem reversão; conteúdo do PR #830 preservado, sem
tocá-lo). A main avançou durante o CI para
`15ef5a686db9a1792573c9b1faa5276993247a36` (merge do #835
VTX-062) e a branch foi ressincronizada em união sem reversão
(frequência em união de 645 ids únicos). Sondagem limitada de variantes do mesmo mecanismo,
só com sintético, reproduziu escapes restantes ligados aos
dois GitHub Apps por papel e à grafia disfarçada: apps dados
como instalados, funcionando ou ativos sem "já", papéis
dividindo o mesmo app, chaves dadas como guardadas no cofre,
app do produtor aprovando o próprio PR, token de instalação
irrestrito, instalação ampla, app único para os dois papéis,
escrita em toda a organização e palavra-chave disfarçada com
formato bidi, caractere tag, homóglifo cirílico e combinador
envolvente, em português e inglês. Fechados no mesmo contrato
fail-closed (formato, combinador envolvente e marca removidos
na normalização), sem sobre-bloquear prosa negada, futura,
versão nem código. A redação espelhada no documento que
casava com o próprio contrato foi generalizada no mesmo PR,
sem apagar a evidência detalhada acima (regressão nova
`test_revisao_821_watchdog_0920_variantes_restantes`: 23
mutações recusadas, 20 controles aceitos; regressão nova e
`test_sem_clausula_contraditoria_no_guia` verdes local, `py_compile`/YAML/JSONL ok, ruff indisponível
local declarado, lint no CI). Declaração de reuso desta
revisão: mesmo contrato, documento e evidência acima, mestre,
diário, INDEX e ROADMAP para reconciliação e registro de
frequência; nenhum validador, script, template ou skill novo.
Parcial nomeada preservada, etiqueta mantida; pendência
nomeada inalterada, dono Samuel: criar os dois GitHub Apps e
guardar as chaves conforme o registro no PR #830 (ainda não
mesclado) e, depois, provisionamento e teste reais pelo
responsável autorizado com evidência sanitizada. Sem custo,
publicação, segredo, dado real ou pessoal ou mudança
administrativa neste PR; só sintético.

## Correção do revisor (watchdog 2026-12-19 09:50)

Reconciliação da HEAD despachada
(`31dc1a3345105c5dcd22971484058ea1ddca8efe`, base/main
`15ef5a686db9a1792573c9b1faa5276993247a36` pós-#835, atrás 0,
etiqueta `precisa do Samuel`, 1 comentário de coordenação já
reconciliado, CI com 20 verdes, `unittest` em execução e sem
vermelho ao despacho; revisores anteriores interrompidos por
timeout após avançar HEADs, sem veredito ou merge, sem
duplicar). Sondagem limitada de variantes do mesmo mecanismo,
só com sintético, reproduziu escapes restantes ligados aos
dois GitHub Apps por papel: apps dados como de pé, prontos
para uso ou já criados em inglês, chaves dadas como guardadas
sem mencionar app, produtor mesclando o próprio PR sem
mencionar app, papéis usando a mesma chave, instalação em
todos os repositórios, permissão plena ou papel de
administrador, token de instalação sem expiração e papel
aprovando com a chave do outro, em português e inglês.
Fechados no mesmo contrato fail-closed, sem sobre-bloquear
prosa negada, futura, versão nem código (regressão nova
`test_revisao_821_watchdog_0950_variantes_restantes`: 17
mutações recusadas, 20 controles aceitos; suíte do arquivo
verde local, `py_compile`/YAML/JSONL ok, ruff indisponível
local declarado, lint no CI). Declaração de reuso desta
revisão: mesmo contrato, documento e evidência acima, mestre,
diário, INDEX e ROADMAP para reconciliação e registro de
frequência em união; nenhum validador, script, template ou
skill novo. Parcial nomeada preservada, etiqueta mantida;
pendência nomeada inalterada, dono Samuel: criar os dois
GitHub Apps e guardar as chaves conforme o registro no
PR #830 (ainda não mesclado) e, depois, provisionamento e
teste reais pelo responsável autorizado com evidência sanitizada.
Sem custo, publicação, segredo, dado real ou pessoal ou
mudança administrativa neste PR; só sintético.
A main avançou durante o CI para
`5c7260958b38a5c858c27b1621979ff1b71c79a4` (merge do
PR #833) e a branch foi ressincronizada em união sem reversão
(diário, mestre, INDEX e frequência em união, sem tocar o
PR #830).

## Correção do revisor (watchdog 2026-12-19 10:20)

Reconciliação da HEAD despachada
(`2a707914272c53cd369f3780ad81ba0ab47bc04e`, base igual à main
`5c7260958b38a5c858c27b1621979ff1b71c79a4` pós-#833, atrás 0,
etiqueta `precisa do Samuel`, 1 comentário de coordenação já
reconciliado, CI com 20 verdes e `unittest` em execução, sem
vermelho; revisores anteriores interrompidos por timeout após
avançar HEADs, sem veredito válido na HEAD atual nem merge, sem
duplicar). Sondagem limitada de variantes do mesmo mecanismo,
só com sintético, reproduziu escapes restantes ligados aos
dois GitHub Apps por papel: apps dados como em produção,
chaves já no cofre em inglês, papéis dividindo a chave,
instalação em qualquer repositório, token de instalação
permanente, aprovação dispensada em inglês sem o verbo de
ligação e chave única para os dois papéis. Fechados no mesmo
contrato fail-closed, sem sobre-bloquear prosa negada ou
futura (regressão nova
`test_revisao_821_watchdog_1020_variantes_restantes`: 12
mutações recusadas, 15 controles aceitos; regressão nova e
`test_sem_clausula_contraditoria_no_guia` verdes local no
archive da HEAD, `py_compile`/YAML/JSONL ok, suíte completa
do arquivo e ruff não rodados local — declarados, ficam no
CI obrigatório na HEAD final exata).
Declaração de reuso desta revisão: skill
`github_official_change`, conector `custom.github-vtx`, mesmo
contrato, documento e evidência acima, mestre, diário, INDEX e
ROADMAP para reconciliação e registro de frequência; nenhum
validador, script, template ou skill novo. Parcial nomeada
preservada, etiqueta mantida; pendência nomeada inalterada,
dono Samuel: criar os dois GitHub Apps e guardar as chaves
conforme o registro da decisão A2-2026-013 no PR #830,
mesclado durante esta revisão (merge
`8c8207fe115458ba42d0ba9e4339e82f6dc088e4`), e, depois,
provisionamento e teste reais pelo responsável autorizado com
evidência sanitizada. Sem custo, publicação, segredo, dado
real ou pessoal ou mudança administrativa neste PR; só
sintético.

Sincronização em união sem reversão pós-#830 nesta revisão:
diário com as notas VTX-292 dos dois PRs e a entrada VTX-227,
mestre com as notas VTX-292/VTX-227 da decisão e as correções
deste PR, INDEX com as linhas dos dois, frequência em união
de 657 ids únicos e arquivos do #830 incluídos, sem reversão.

## Correção do revisor (watchdog 2026-12-19 10:50)

Reconciliação da HEAD despachada
(`37751488e64f693467af9225ed8229b2f7b1cab9`, base igual à main
`8c8207fe115458ba42d0ba9e4339e82f6dc088e4` pós-#830, atrás 0,
etiqueta `precisa do Samuel`, 1 comentário de coordenação já
reconciliado, nenhum veredito válido na HEAD atual, CI com 20
verdes e `unittest` em execução, sem vermelho; revisores
anteriores interrompidos por timeout após avançar HEADs, sem
veredito ou merge, sem duplicar). Regra nova de Samuel às
11:00: 1 PR aberto por vez no total, produção em paralelo nos
bastidores sem abrir PR; este PR é o primeiro da drenagem da
transição (#821, depois #836, depois #837), sem PR novo
enquanto houver qualquer PR aberto. Sondagem limitada de
variantes do mesmo mecanismo, só com sintético, reproduziu
escapes restantes ligados aos dois GitHub Apps por papel: apps
rodando ou prontos, chave guardada no cofre no singular, app
ou chave compartilhado entre os papéis, instalação na
organização inteira, token de instalação sem prazo ou
vitalício, chaves geradas e guardadas em inglês e escrita em
todos os repositórios sem mencionar app. Fechados no mesmo
contrato fail-closed, sem sobre-bloquear prosa negada ou
futura (regressão nova
`test_revisao_821_watchdog_1050_variantes_restantes`: 16
mutações recusadas, 19 controles aceitos; regressão nova e
`test_sem_clausula_contraditoria_no_guia` verdes local,
`py_compile`/YAML/JSONL ok, ruff indisponível local declarado,
lint no CI obrigatório na HEAD final exata). Declaração de
reuso desta revisão: skill `github_official_change`, conector
`custom.github-vtx`, mesmo contrato, documento e evidência
acima, mestre, diário, INDEX e ROADMAP para reconciliação e
registro de frequência em união; nenhum validador, script,
template ou skill novo. Parcial nomeada preservada, etiqueta
mantida; pendência nomeada inalterada, dono Samuel: criar os
dois GitHub Apps e guardar as chaves conforme o registro da
decisão A2-2026-013 já mesclado no PR #830, e, depois,
provisionamento e teste reais pelo responsável autorizado com
evidência sanitizada. Sem custo, publicação, segredo, dado
real ou pessoal ou mudança administrativa neste PR; só
sintético.

## Revisão watchdog 11:35 (drenagem 1 PR por vez)

Revisor corretor independente, watchdog 2026-12-19 11:35
America/Sao_Paulo, primeiro da drenagem da transição da regra de
Samuel das 11:00 (1 PR por vez; depois #836 e #837, sem PR novo
ao mesclar). HEAD despachada
`3f49cffeb59c6a565c1640e4fe8f9eefabb98796` reconfirmada pela API
aberta, atrás 0 da main `8c8207fe115458ba42d0ba9e4339e82f6dc088e4`
(merge do #830), etiqueta `precisa do Samuel`, 1 comentário de
coordenação já reconciliado, nenhum veredito válido na HEAD atual,
CI sem vermelho com `unittest` em execução; revisor anterior
cancelado sem veredito ou merge, sem duplicar.

Achados bloqueantes corrigidos no mesmo PR: o campo
`decisoes_a2: [A2-2026-013]` da VTX-292, presente na main
pós-#830, tinha sido removido na HEAD despachada e foi restaurado
em união sem reversão; a entrada duplicada do `knowledge/INDEX.md`
(mesmo título e link da linha já existente) foi substituída pela
entrada desta evidência. Sondagem limitada de variantes do mesmo
mecanismo, só com sintético, reproduziu escapes restantes ligados
aos dois GitHub Apps por papel: um app para os dois papéis sem
dizer compartilhado, instalação em todos os repositórios ou
liberada na organização, token de instalação eterno e chave única
compartilhada sem nomear papel. Fechados no mesmo contrato
fail-closed, sem sobre-bloquear prosa negada ou futura (regressão
nova `test_revisao_821_watchdog_1135_variantes_restantes`: 11
mutações recusadas, 14 controles aceitos; regressão nova e
`test_sem_clausula_contraditoria_no_guia` verdes local,
`py_compile`/YAML/JSONL ok, ruff indisponível local declarado,
lint no CI obrigatório na HEAD final exata). Declaração de reuso
desta revisão: skill `github_official_change`, conector
`custom.github-vtx`, mesmo contrato, documento e evidência acima,
mestre, diário, INDEX e ROADMAP para reconciliação e registro de
frequência em união; nenhum validador, script, template ou skill
novo. Parcial nomeada preservada, etiqueta mantida; pendência
nomeada inalterada, dono Samuel: criar os dois GitHub Apps e
guardar as chaves conforme o registro da decisão A2-2026-013 já
mesclado no PR #830, e, depois, provisionamento e teste reais
pelo responsável autorizado com evidência sanitizada. Sem custo,
publicação, segredo, dado real ou pessoal ou mudança
administrativa neste PR; só sintético.

## Correção do revisor (watchdog 2026-12-19 12:05)

Revisor corretor independente, watchdog 2026-12-19 12:05
America/Sao_Paulo, primeiro da drenagem da transição da regra de
Samuel das 11:00 refinada às 11:08/11:18/11:19 (1 PR por vez,
múltiplos só com arquivos disjuntos; depois #836 e #837, sem PR
novo ao mesclar). HEAD despachada
`6ed1ea09e16efb6267919880a61d4134632aaa93` reconfirmada pela API
aberta, atrás 0 da main `8c8207fe115458ba42d0ba9e4339e82f6dc088e4`
(merge do #830), etiqueta `precisa do Samuel`, 1 comentário de
coordenação já reconciliado, nenhum veredito válido na HEAD atual;
revisor anterior (11:35) cancelado sem veredito ou merge, sem
duplicar.

Achado bloqueante de CI corrigido no mesmo PR: na HEAD despachada
o job `unittest` foi cancelado pelo timeout de 25 min e o
`ci-required` ficou vermelho (20 checks verdes). Causa: com mais
de 512 padrões, `re.finditer` com string estourava o cache de
regex do Python e recompilava a cada cláusula, e as 563 mutações
aplicadas ao documento inteiro revarriam as cláusulas do documento
a cada mutação. Correção sem mudar a semântica do contrato:
padrões pré-compilados uma vez e cache por cláusula (função pura);
o arquivo inteiro passou a rodar local em cerca de 14,5 s
(34 testes, OK), contra o estouro de 25 min no CI. A suíte
completa do arquivo também expôs sobre-bloqueios latentes de
revisões anteriores (negação inglesa no prefixo do segmento,
`private key never shared`, futuro em "guardará as chaves no
cofre"), corrigidos sem liberar a cláusula contraditória.

Sondagem limitada de variantes do mesmo mecanismo, só com
sintético, reproduziu escapes restantes ligados aos dois GitHub
Apps por papel: um só app atendendo produtor e revisor, token de
instalação que nunca expira em inglês, mesma chave servindo aos
dois papéis, produtor/revisor revisando ou aprovando o próprio PR
e chave do app no repositório. Fechados no mesmo contrato
fail-closed, sem sobre-bloquear prosa negada ou futura (regressão
nova `test_revisao_821_watchdog_1205_variantes_restantes`: 12
mutações recusadas, 13 controles aceitos; arquivo inteiro
34/34 local no archive da HEAD corrigida, YAML/JSONL ok, ruff
indisponível local declarado, lint no CI obrigatório na HEAD
final exata). Declaração de reuso desta revisão: skill
`github_official_change`, conector `custom.github-vtx`, mesmo
contrato, documento e evidência acima, mestre, diário, INDEX e
ROADMAP para reconciliação e registro de frequência em união;
nenhum validador, script, template ou skill novo. Parcial nomeada
preservada, etiqueta mantida; pendência nomeada inalterada, dono
Samuel: criar os dois GitHub Apps e o token da VTX-305 pelo
roteiro agrupado, guardar as chaves conforme a decisão
A2-2026-013 já mesclada no PR #830, e, depois, provisionamento e
teste reais pelo responsável autorizado com evidência sanitizada.
Sem custo, publicação, segredo, dado real ou pessoal ou mudança
administrativa neste PR; só sintético.

## Correção do revisor (watchdog 2026-12-19 12:35)

Revisor corretor independente, watchdog 2026-12-19 12:35
America/Sao_Paulo, primeiro da drenagem da transição da regra de
Samuel das 11:00 refinada às 11:08/11:18/11:19 (1 PR por vez,
múltiplos só com arquivos disjuntos; depois #836 e #837, sem PR
novo ao mesclar). HEAD despachada
`cbb89367cb106875f80bb2d5882af792ac233f02` reconfirmada pela API
aberta, atrás 0 da main `8c8207fe115458ba42d0ba9e4339e82f6dc088e4`
(merge do #830), etiqueta `precisa do Samuel`, 1 comentário de
coordenação já reconciliado, nenhum veredito válido na HEAD atual;
revisor anterior (12:05) encerrou por timeout sem veredito ou
merge após corrigir o timeout do `unittest`, sem duplicar. A
correção de desempenho do 12:05 foi reverificada local no archive
da HEAD despachada: arquivo inteiro 34/34 em cerca de 15 s. O
`unittest` dessa HEAD terminou vermelho no CI (20 checks verdes,
`unittest`/`ci-required` vermelhos, suíte completa em 718 s sem
timeout): 8 registros de frequência deste PR tinham descrição de
lacuna acima do teto de 240 caracteres do esquema. As descrições
foram encurtadas sem apagar o sentido e o arquivo inteiro passou
a validar no esquema local (`validar_registro_acesso` sem
inválidos), junto do registro desta revisão já dentro do teto.

Sondagem limitada de variantes do mesmo mecanismo, só com
sintético, reproduziu escapes restantes ligados aos dois GitHub
Apps por papel: produtor e revisor com a mesma identidade ou o
mesmo login em português, o mesmo app aprovando ou mesclando o
próprio PR e o app revisor aprovando o PR que ele mesmo produziu.
A mesma sondagem achou sobre-bloqueio da prosa legítima de apps
separados ("um app para produtor e outro para revisor"), que os
padrões de "um app" recusavam. Fechados os escapes e corrigido o
sobre-bloqueio no mesmo contrato fail-closed, sem liberar a
cláusula que junta os dois papéis num app só nem prosa negada
(regressão nova `test_revisao_821_watchdog_1235_variantes_restantes`:
6 mutações recusadas, 8 controles aceitos; arquivo inteiro 35/35
local no archive da HEAD corrigida, `validar_backlog.py` e
`validar_index.py` ok, YAML/JSONL ok, ruff indisponível local
declarado, lint no CI obrigatório na HEAD final exata).
Declaração de reuso desta revisão: skill
`github_official_change`, conector `custom.github-vtx`, mesmo
contrato, documento e evidência acima, mestre, diário, INDEX e
ROADMAP para reconciliação e registro de frequência em união;
nenhum validador, script, template ou skill novo. Parcial nomeada
preservada, etiqueta mantida; pendência nomeada inalterada, dono
Samuel: criar os dois GitHub Apps e o token da VTX-305 pelo
roteiro agrupado, guardar as chaves conforme a decisão
A2-2026-013 já mesclada no PR #830, e, depois, provisionamento e
teste reais pelo responsável autorizado com evidência sanitizada.
Sem custo, publicação, segredo, dado real ou pessoal ou mudança
administrativa neste PR; só sintético.
