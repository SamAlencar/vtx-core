# VTX-160 — portão contra ativação contraditória das minutas jurídicas (2026-12-19)

Parcial nomeada (não concluída), status `aguardando` preservado. Rodada
watchdog das 01:50 de 2026-12-19 sobre a main `766cadb0`, fila de 3 PRs
abertos (#818 VTX-083, #817 VTX-158, #812 VTX-285, com revisores), abaixo do
teto de trabalho em andamento de 4 de Samuel (14:49), área disjunta das três
e da frente produtora do ChatGPT, que ainda não abriu PR.

## Lacuna reproduzida (só sintético)

O contrato mesclado de `tests/test_vtx160_documentos_juridicos.py` só exigia
a presença das marcas de minuta não vigente. Sondagem própria com 22
afirmações contraditórias de ativação anexadas ao README do pacote
(publicação/vigência, aprovação do Samuel e de advogado, DPO nomeado e canal
ativo, fornecedor confirmado, coleta de dado real, conformidade declarada,
base legal/retenção definidas, transferência autorizada, contrato assinado,
piloto com usuários reais, VTX-083 ativada, consentimento obtido, canal
operacional, dado real ao provedor de IA, preços/cobrança ativos, inglês,
grafia leet e checklist marcado) passou verde na suíte então vigente (9/9):
a negação e a afirmação contraditória coexistiam sem recusa.

## Correção fail-closed

Mesmo contrato, sem validador novo: `afirmacoes_contraditorias` varre os
quatro documentos do pacote por cláusula (linhas quebradas de um parágrafo
juntas), normalizando caixa, acento, homóglifo, leet, letra espaçada e hífen
interno, e recusa afirmação de publicação, vigência, aprovação, nomeação,
fornecedor, coleta/tratamento de dado real, conformidade, base
legal/retenção, transferência, assinatura, piloto em operação, VTX-083
ativada, consentimento, cobrança ou comunicação à ANPD. Item de checklist
desmarcado e cláusula negada ou pendente seguem prosa de portão legítima;
checklist marcado afirmando ativação é recusado. Espelho no README do pacote
jurídico. Regressão nova com 39 mutações sintéticas recusadas e 10 controles
de prosa de portão aceitos; suíte do arquivo 12/12 local em árvore simulada,
`py_compile` ok, ruff indisponível local declarado (lint no CI).

## Declaração de reuso

- Reaproveitado: o próprio contrato da VTX-160
  (`tests/test_vtx160_documentos_juridicos.py`) e o pacote jurídico em
  `projects/plataforma-projetos/docs/juridico/` — úteis, são o objeto do
  portão; a evidência anterior
  `docs/evidencias/vtx-160-minutas-juridicas-2026-12-17.md` — útil para o
  estado e os donos do restante.
- Consultado: `knowledge/INDEX.md`, `backlog/projeto.yaml`,
  `backlog/2026-12-19.yaml`, `registro/frequencia-acesso/esquema.json` e o
  registro de frequência vigente — úteis para reconciliação e registro.
- Lacuna: nenhum validador genérico de afirmação contraditória reutilizável
  entre pacotes foi encontrado; o padrão de sondagem sintética dos portões
  recentes (VTX-161/VTX-083) foi seguido no mesmo contrato, sem duplicar
  validador.

## Pendência nomeada (inalterada)

Dono Samuel: gatilho comercial e ativação da VTX-083, designação de
encarregado e canal, bases legais e retenção por categoria,
fornecedores/regiões/instrumentos, conferência do inventário contra a
implementação real, revisão por advogado e aprovação expressa para
publicar/adotar. Sem A2 executada, custo, publicação, assinatura, cobrança,
segredo ou dado real/pessoal; só sintético. Produtor não revisa nem mescla o
próprio PR; branch congelada após abrir.

## Revisão corretora independente (watchdog 01:50, 2026-12-19)

HEAD do produtor `98664e66` reconfirmada sobre a main `766cadb0`,
etiqueta `precisa do Samuel`, 0 comentários, `lint-python` vermelho:
PLW2901 na linha 77 do teste (variável do loop sobrescrita), diagnosticado
pelo log do job e corrigido renomeando a variável, sem mudar a semântica.
A main avançou para `6d765a5b` durante a revisão (merge do PR #812 entre
outros); sincronização em união sem reversão neste mesmo PR (diário,
mestre só a nota da VTX-160, INDEX com as linhas da VTX-285 e da VTX-160,
frequência em união de ids únicos, arquivos da main preservados como
estão). ROADMAP fora do diff: status `aguardando` e título inalterados,
paridade pelo gate `qualidade` no CI.

Sondagem limitada de variantes do mesmo mecanismo, só com sintético,
reproduziu escapes da HEAD do produtor: pendência ou negação citada
depois da afirmação escondia a ativação ("publicados e vigentes,
aguardando apenas divulgação", "publicados sem revisão", "não apenas
publicados", "publicada, pendente só o anúncio") e sinônimos passavam
verdes (já valem/passaram a valer, uso autorizado/liberado para uso,
encarregado indicado, canal aberto, fornecedor escolhido, tratamos/
compartilhamos/transferimos, conformidade alcançada, base legal e
retenção com valor após dois-pontos, termos assinados, clientes pagando,
cobrança em curso, inglês approved by/in force/data collection, letra
com ponto). Correção no mesmo contrato, fail-closed: marcador de
pendência só suprime a afirmação que alcança (antes, em janela, ou dentro
do trecho casado; negação com verbo logo depois segue prosa de portão,
como "entrada em vigor ... não são autorizadas"), "não apenas" afirma, e
os sinônimos entraram nos padrões, com espelho no README do pacote.
Regressão nova `test_revisao_819_pendencia_posterior_e_sinonimos` com 28
mutações recusadas e 6 controles aceitos; suíte do arquivo 13/13 local em
árvore simulada, `py_compile`/YAML/JSONL ok, ruff indisponível local
declarado (lint no CI). Registro de frequência do produtor corrigido no
tipo de arquivo (`conhecimento` fora do enum do esquema virou
`knowledge`), sem apagar registro, mais o registro desta revisão.

Declaração de reuso desta revisão: reaproveitados o contrato da VTX-160,
o pacote jurídico, esta evidência e o esquema de frequência — úteis, são
o objeto e o registro da correção; consultados o log do job
`lint-python`, o diário/mestre/INDEX e o registro de frequência da main
atual — úteis para diagnóstico e união. Lacuna: nenhum validador genérico
de afirmação contraditória reutilizável entre pacotes, como já declarado
pelo produtor; o mesmo contrato foi endurecido sem duplicar validador.

Parcial nomeada preservada, pendência inalterada, dono Samuel: gatilho
comercial e ativação da VTX-083, designação de encarregado e canal,
bases legais e retenção, fornecedores/instrumentos, inventário contra a
implementação real, revisão por advogado e aprovação expressa para
publicar/adotar. Sem A2 executada, custo, publicação, assinatura,
cobrança, segredo ou dado real/pessoal; só sintético.

## Revisão corretora complementar (watchdog 02:20, 2026-12-19)

A reconfirmação do log de `lint-python` na HEAD `c2a67ead` identificou PLW2901: o normalizador sobrescrevia a variável de iteração. A correção final usa variável separada para o token normalizado, sem alterar o resultado pretendido.

Na revisão semântica do mesmo contrato, foi identificado um falso negativo adicional: marcador de pendência não relacionado, apenas por aparecer antes da afirmação na mesma cláusula, podia suprimi-la. A supressão foi restringida à negação gramatical imediatamente ligada ao predicado, a marcador prospectivo/proibitório que governa a mesma ação antes de vírgula/ponto e vírgula, ou à negação pós-predicado específica de "entrada em vigor não autorizada"; pendência alheia separada por vírgula não suprime afirmação positiva. Removida a supressão ampla por marcadores anteriores e posteriores. Foram acrescentadas regressões sintéticas para afirmação positiva precedida por pendência alheia (inclusive após vírgula), publicação autorizada e adoção das minutas, além de controles de negação direta e publicação futura condicionada. Nenhum dado real/pessoal foi usado.

A declaração de reuso permanece: contrato e pacote jurídico reaproveitados; logs CI, esquema, backlog, diário e INDEX consultados; nenhum validador genérico novo introduzido. A entrada de frequência do revisor foi mantida, mas corrigida para `em_andamento`/CI `desconhecido` até a conclusão da CI e emissão do veredito; não há aprovação antecipada.

Parcial nomeada e etiqueta `precisa do Samuel` preservadas. Pendências exclusivas de Samuel inalteradas: gatilho/ativação VTX-083, encarregado e canal, bases legais/retenção, fornecedores/instrumentos, conferência do inventário real, advogado e aprovação expressa. Sem A2, custo, publicação, segredo ou dado real/pessoal.

## Revisão watchdog 03:20 — diagnóstico e sincronização

A CI na HEAD anterior `dabcb6f12a5e6d8a19d3f76e95e3b1ca5043e3c5` terminou com 2 falhas no unittest: (1) controles legítimos em forma negativa/explicativa no README foram tratados como ativação positiva; (2) a allowlist VTX-187 exigia o tamanho/hash da origem externa `SamAlencar/plataforma-projetos`, mas a revisão havia substituído indevidamente pelos valores do README espelhado no repositório atual. Correções: negação coordenada `nem`, construções `não significa`/`não se presume` e marcadores de negação no mesmo segmento ampliados, com regressões sintéticas para os controles legítimos; manifesto restaurado ao valor original da origem externa (6056 bytes, blob `c956ff01bd3d32d1a5bdd074ee9d25d7a67a7e8c`). O README local permanece com o novo texto de portão, mas não é tratado como atualização da origem externa.

A main avançou para `d955f70a5046f5a1b7473a4860a824981cc9ba37`. União criada com main como primeiro pai e a HEAD revisada como segundo pai; mudanças de VTX-309 e demais alterações da main preservadas. Diário, backlog mestre, INDEX e frequência foram reconciliados sem duplicar IDs. ROADMAP não alterado. Reuso: contrato VTX-160 e pacote jurídico reaproveitados; manifesto VTX-187, CI, backlog, INDEX e frequência consultados; nenhum validador genérico novo. Registro de frequência do revisor atualizado. CI integral na HEAD da união ainda precisa terminar; nenhum veredito ou merge foi emitido.

Parcial nomeada/etiqueta preservadas. Pendências de Samuel inalteradas: gatilho comercial e ativação da VTX-083, encarregado/canal, bases legais/retenção, fornecedores, inventário contra implementação real, advogado e aprovação expressa. Sem A2, custo, publicação, segredo ou dado real/pessoal; só sintético.

## Sincronização watchdog 03:20 — main avançou novamente

A API confirmou a main `43862a7dce98f4d01367f696a585744d66c91077`, com três commits novos após a união anterior, incluindo a parcial VTX-161. União refeita com a main atual como primeiro pai e a HEAD VTX-160 anterior como segundo pai. Preservadas as alterações de VTX-161 (backlog diário/mestre, evidência, INDEX, documento e testes), as alterações VTX-160 reaplicadas nos arquivos sobrepostos e os três IDs de frequência VTX-160 acrescentados sem duplicar os registros de VTX-161/VTX-309. Frequência final reconciliada: 583 IDs únicos. ROADMAP não alterado. A CI anterior foi invalidada pela nova base; aguardar CI integral na nova HEAD. Reuso: VTX-160 reaproveitada, VTX-161/manifesto/CI consultados; nenhum validador genérico novo.

## Revisão corretora watchdog 05:05 — diagnóstico, união e correções

A API confirmou a main fa792bb8dc2d5c8a94dc225d6712b0376aa3d3c3 e a HEAD anterior do PR 661b910653fa7eca032029e12fdacdc027aa996c. A comparação apontou 24 commits exclusivos do PR e 19 exclusivos da main, com base comum em 43862a7dce98f4d01367f696a585744d66c91077. A sincronização preserva os dois históricos como pais do commit de união; os arquivos da main são a base e somente os deltas VTX-160 são reaplicados.

O unittest anterior registrou sete falhas: três falsos positivos de prosa jurídica prospectiva/explicativa, um falso positivo na cláusula negativa do próprio portão, uma divergência do README espelhado em relação ao manifesto VTX-187 e duas falhas de frequência causadas pela mesma entrada inválida. O README local foi restaurado exatamente aos bytes da origem externa do manifesto (6056 bytes; blob c956ff01bd3d32d1a5bdd074ee9d25d7a67a7e8c); o texto do novo portão permanece documentado nesta evidência e testado pelo contrato, sem alterar o artefato de origem externa.

No contrato VTX-160, o controle negativo explícito 'nenhuma cláusula pode afirmar' passou a ser tratado como proibição, e não como afirmação. O marcador prospectivo 'deverá observar' protege a obrigação futura na mesma cláusula; 'prazos legais vigentes' não é confundido com vigência das minutas. Regressões sintéticas foram adicionadas para esses três controles, mantendo padrões positivos de publicação/vigência sob detecção.

A frequência foi reconciliada por união de IDs: 590 registros da main e três registros exclusivos da VTX-160, totalizando 593 antes desta rodada. A entrada de revisão anterior foi corrigida sem apagar histórico: descrição reduzida de 270 para menos de 240 caracteres, dentro do esquema. Esta rodada acrescenta um ID próprio, resultando em 594 IDs únicos. Nenhum registro foi sobrescrito por colisão. Diário e mestre preservam VTX-160 como aguardando; a entrada do INDEX foi reaplicada. ROADMAP permanece intocado e só poderia ser regenerado pelo gerador oficial.

Reuso: contrato e pacote jurídico VTX-160 reaproveitados; manifesto VTX-187, validador de frequência, esquema, backlog, INDEX e CI consultados. Nenhum validador genérico novo. Só dados sintéticos; sem A2, custo, publicação, segredo ou dado real/pessoal.

Aguardando CI integral na HEAD final exata. A identidade GitHub que executa as mutações coincide com a autoria do PR; portanto a revisão formal independente continua bloqueada pelo GitHub e não será simulada nem contornada. A parcial nomeada, status aguardando e etiqueta precisa do Samuel permanecem; pendências do Samuel inalteradas.

## Correção após CI da HEAD 0d0068b — segunda rodada

O CI integral da HEAD 0d0068b concluiu com quatro falhas no unittest (2056 testes): duas variantes positivas de ativação foram indevidamente suprimidas porque o marcador de pendência de outra ação atravessava uma vírgula; duas falhas de frequência repetiam a mesma linha inválida. A correção semântica mantém o marcador genérico dentro do mesmo trecho sem atravessar vírgula, ponto e vírgula ou barra vertical, e trata separadamente a obrigação futura 'deverá observar'. O padrão geral de vigência foi preservado; apenas 'prazos legais vigentes' é excluído como referência a prazo legal, sem excluir 'termos publicados e vigentes'. Regressões sintéticas mantêm as duas afirmações positivas sob bloqueio e as duas obrigações legais futuras como controles legítimos.

A falha de frequência remanescente foi identificada no registro VTX-160 do watchdog 03:20: o campo sucesso_fluxo.ci continha 'failure', fora do enum do esquema; substituído pelo valor válido 'vermelho', sem apagar nem duplicar registro. A união continua por IDs únicos e a nova rodada foi registrada com ID próprio. O README espelhado permanece restaurado ao blob de origem do manifesto VTX-187; status VTX-160 'aguardando', etiqueta 'precisa do Samuel' e ROADMAP inalterados.

Aguarda-se nova CI integral na HEAD final. A revisão formal independente segue bloqueada porque o GitHub identifica a identidade conectada como autora do PR; não será feita aprovação ou mesclagem pelo autor. Sem A2, custo, publicação, segredo ou dado real/pessoal; somente sintético.

## Sincronização adicional após avanço da main c342cb4d

A API reconfirmou a main c342cb4dc60fa814567ccabeac8ac96068027545, três commits à frente da base anterior 6500c155f0dcd65f6d44a35eada3968e6c9d195d. A comparação identificou alterações VTX-261 em backlog diário/mestre, INDEX e frequência, além de templates/testes da proposta técnica. A união usa a main atual como primeiro pai e a HEAD VTX-160 ee2d5185d28e964320cbc99532e0792f1cfd3c75 como segundo pai; VTX-261, templates e testes da main são preservados, e somente os deltas VTX-160 são reaplicados nos arquivos compartilhados.

A frequência foi reconciliada por IDs únicos: 595 registros da main atual e cinco registros exclusivos da VTX-160, mais o registro desta sincronização, totalizando 601 IDs únicos. Os dois IDs de frequência da VTX-261 presentes na main foram preservados; nenhum ID foi duplicado. ROADMAP não foi alterado; status VTX-160 segue aguardando e etiqueta precisa do Samuel permanece.

A CI integral anterior estava verde na HEAD ee2d5185, mas não valida a nova base. Aguardar nova execução integral na HEAD final exata. Nenhuma decisão A2, custo, publicação, segredo ou dado real/pessoal; somente sintético.

## Revisão corretora escalada watchdog 06:35 — união e adjacência

A API reconfirmou a HEAD `8d454c5c4e876f9997a26f68c75e1a6e456d96ad` com CI integral 22/22 verde, etiqueta `precisa do Samuel` e 0 comentários, mas a main avançou para `ef0bcd422b315fc9bbfa8a5d30074527763dd96c` (merge do PR #827, VTX-251 parcial nomeada), deixando o PR dirty. União sem reversão: arquivos da main como base e somente os deltas VTX-160 reaplicados nos sobrepostos (diário, mestre, INDEX e frequência); frequência em união de ids únicos a partir das linhas da main, sem churn de resserialização dos registros comuns, mais os registros exclusivos VTX-160 e o registro desta revisão. ROADMAP fora do diff; status `aguardando` preservado.

Sondagem limitada de variantes do mesmo mecanismo, só com sintético, reproduziu escapes na HEAD despachada: o advérbio "já" entre substantivo e particípio quebrava padrões de adjacência ("contrato já assinado", "cobrança já iniciada", "aprovado já pelo Samuel", "revisão por advogado já concluída", "assinatura já cobrada", "clientes já pagando", "dados já coletados", "termos já aceitos"), "os termos já estão valendo" e "encarregado já escolhido" passavam verdes, e "minutas ainda não adotadas" era falso positivo. Correção no mesmo contrato, fail-closed: adjacências aceitam o "já" opcional, "já/estão valendo" e encarregado "escolhido" entram nos padrões, e a negação no predicado/pós-predicado cobre adotado/aceito/cobrado/escolhido/coletado/enviado/armazenado/valendo, com "nem" na negação direta. Sem sobrebloquear o "dados enviados" descritivo do inventário da política (exige-se "dados já coletados/enviados/armazenados"). Regressão nova `test_revisao_819_watchdog_0635_ja_quebra_adjacencia`: 10 mutações recusadas e 5 controles aceitos; suíte do arquivo 14/14 local em árvore simulada, `py_compile`/YAML/JSONL ok, ruff indisponível local declarado (lint conferido no CI).

Declaração de reuso do revisor: contrato e pacote jurídico VTX-160 reaproveitados; evidência, diário, mestre, INDEX, frequência e CI consultados; nenhum validador genérico novo. Lacuna: nenhuma reaproveitável além do próprio contrato. Parcial nomeada e etiqueta preservadas; pendências de Samuel inalteradas (gatilho comercial/ativação VTX-083, encarregado e canal, bases legais/retenção, fornecedores/instrumentos, inventário contra implementação real, revisão por advogado e aprovação expressa). Sem A2, custo, publicação, segredo ou dado real/pessoal; só sintético. Aguardar CI integral verde na HEAD final exata antes de veredito e merge.

Ressincronização: com a CI integral 22/22 verde na HEAD `698a38ae4f0a83abfaeaef5fa0087e560a378d1f`, a main avançou para `dc100006010facc03ace2b1758be6c5fc05e9a93` (merge do PR #828, VTX-252 parcial nomeada) antes do veredito. União refeita sem reversão sobre a nova main (VTX-252 preservada; diário, mestre, INDEX e frequência reconciliados, frequência em união de 606 ids únicos); nova CI integral necessária na HEAD resultante. Parcial nomeada, status `aguardando`, etiqueta e pendências de Samuel inalterados; só sintético.

## Revisão corretora escalada watchdog 07:05 — supressão e sinônimos

Reconciliação sem duplicar: HEAD despachada `dbfe17a2799add58af9c4bab22474e7d84ddf46e` reconfirmada atrás 0 sobre a main `dc100006010facc03ace2b1758be6c5fc05e9a93`, etiqueta `precisa do Samuel`, 0 comentários/reviews, CI sem vermelho com `unittest` em execução; revisor anterior avançou a HEAD sem veredito/merge. Fila acima do teto WIP de 4; nenhum follow-up parcial novo.

Sondagem limitada de variantes do mesmo mecanismo, só com sintético, reproduziu escapes na HEAD despachada: pendência de outra ação sem vírgula suprimia afirmação positiva ("aguardando apenas divulgação os termos foram publicados", "pendente só o anúncio a política já está publicada"), negação documental atravessava vírgula e dois-pontos, marcador futuro suprimia estado já afirmado ("será divulgado em breve e os termos já estão publicados"), o padrão `vtx-083` nunca casava após a normalização de hífen, e sinônimos do mesmo mecanismo passavam verdes (validados pelo advogado, Samuel liberou a publicação, encarregado empossado, canal recebendo pedidos, fornecedor fechado, conformidade atestada/LGPD cumprida, retenção/base legal fixadas, transferência em andamento, contratos firmados, piloto rodando, consentimento colhido, cobrança começou, ANPD notificada, disponível ao público, termos regem, VTX-083 em operação e inglês lawyer approved/being collected/terms are binding). Correção no mesmo contrato, fail-closed: `aguardando/pendente` deixam de suprimir, negação documental/lista não atravessa vírgula/dois-pontos, marcador futuro não suprime cópula presente/passada já afirmada, `vtx[ -]?083` casa nas variantes de hífen, sinônimos entram nos padrões e a negação no predicado cobre os particípios novos. Sem sobrebloquear prosa negada/futura nem o pacote jurídico. Regressão nova `test_revisao_819_watchdog_0705_supressao_e_sinonimos`: 24 mutações recusadas e 8 controles aceitos; suíte do arquivo 15/15 local em árvore simulada, `py_compile`/YAML/JSONL ok, ruff indisponível local declarado (lint conferido no CI).

Declaração de reuso do revisor: contrato e pacote jurídico VTX-160 reaproveitados; evidência, diário, mestre, INDEX, frequência e CI consultados; nenhum validador genérico novo. Lacuna: nenhuma reaproveitável além do próprio contrato. Parcial nomeada, status `aguardando` e etiqueta preservados; pendências de Samuel inalteradas (gatilho comercial/ativação VTX-083, encarregado e canal, bases legais/retenção, fornecedores/instrumentos, inventário contra implementação real, revisão por advogado e aprovação expressa). ROADMAP fora do diff. Sem A2, custo, publicação, segredo ou dado real/pessoal; só sintético. Aguardar CI integral verde na HEAD final exata antes de veredito e merge.

Ressincronização watchdog 07:05: com a CI integral 22/22 verde na HEAD `31f230b751a24fdd93e50eb61f097a36c47e14d4`, a main avançou para `559d6c7351e68ed3f5ea82587d5873002d1b3ccc` (merge do PR #829, VTX-251 parcial nomeada) antes do veredito. União refeita sem reversão sobre a nova main (VTX-251 preservada; diário, mestre, INDEX e frequência reconciliados, frequência em união de 610 ids únicos); nova CI integral necessária na HEAD resultante. Parcial nomeada, status `aguardando`, etiqueta e pendências de Samuel inalterados; só sintético.

Revisão corretora escalada watchdog 07:50: HEAD despachada `bb54d19fca07712dfdc19a8b71b5321ebba99dfd` atrás 0 da main `559d6c7351e68ed3f5ea82587d5873002d1b3ccc`, CI 22/22 verde, etiqueta `precisa do Samuel`, 0 comentários — revisor anterior cancelado sem resultado, reconciliado sem duplicar. Sondagem limitada de variantes do mesmo mecanismo só com sintético reproduziu escapes e fechou no mesmo contrato fail-closed (passou a vigorar, vigora desde, está valendo, divulgados/divulgamos, deu o ok, aval recebido, parecer favorável do advogado, encarregado em exercício, nomeação feita, contratamos fornecedor, coleta/tratamento em andamento, em conformidade, dados transferidos, assinatura concluída, piloto com clientes reais, deram consentimento, acessível ao público e inglês legally binding/being processed), sem sobrebloquear prosa negada/futura (regressão nova `test_revisao_819_watchdog_0750_variantes_restantes` 21 mutações recusadas/8 controles aceitos, suíte do arquivo 16/16 local em árvore simulada, `py_compile`/YAML/JSONL ok, ruff indisponível local declarado, lint conferido no CI).

Declaração de reuso do revisor: contrato e pacote jurídico VTX-160 reaproveitados; evidência, diário, mestre, INDEX, frequência e CI consultados; nenhum validador genérico novo. Lacuna: nenhuma reaproveitável além do próprio contrato. Parcial nomeada, status `aguardando` e etiqueta preservados; pendências de Samuel inalteradas (gatilho comercial/ativação VTX-083, encarregado e canal, bases legais/retenção, fornecedores/instrumentos, inventário contra implementação real, revisão por advogado e aprovação expressa). ROADMAP fora do diff. Sem A2, custo, publicação, segredo ou dado real/pessoal; só sintético. Aguardar CI integral verde na HEAD final exata antes de veredito e merge.
