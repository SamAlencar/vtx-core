# Pontos de aprovação e portões do GitHub

## Portões desejados (configuração-alvo)

- Branch principal protegida: sem push direto, PR obrigatório.
- CI verde obrigatório antes do merge, usando um único check agregado estável: `ci-required`.
- O check agregado só passa quando todos os jobs da workflow `testes` concluem com sucesso: `unittest`, `lint-python`, `lint-markdown`, `ifc-web`, `web-next`, `web-gerado`, `site`, `site-gerado`, `api`, `api-gerado` e `qualidade`.
- Push da workflow de CI é limitado à `main`; branches de PR são validadas pelo evento `pull_request`, evitando duplicidade de checks com o mesmo nome no SHA do PR.
- Exigir ao menos uma revisão aprovada por identidade diferente do autor, descartar aprovações obsoletas após novos commits e exigir resolução das conversas.
- Bloquear force-push e exclusão da branch principal.
- Etiqueta "precisa do Samuel" em mudança de regra, permissão ou ferramenta de agente.

## Estado observado em 15/12/2026

Consultas de leitura à API do GitHub:

- `GET /repos/SamAlencar/vtx-core/branches/main`: `protected: true`; a branch está sob proteção.
- `GET /repos/SamAlencar/vtx-core/rulesets/29515867`: ruleset `Proteção da main`, `enforcement: active`, aplicado a `refs/heads/main`.
- Regras ativas: bloqueio de exclusão, bloqueio de non-fast-forward, PR obrigatório e checks obrigatórios `unittest`, `lint-python`, `qualidade` e `ci-required`.
- Lacunas ainda verificadas no ruleset: `required_approving_review_count: 0`, `dismiss_stale_reviews_on_push: false` e `required_review_thread_resolution: false`.

Conclusão: a proteção administrativa da `main` está ativa, mas o portão de revisão independente ainda não está completo no ruleset. Não afirmar que há exigência administrativa de aprovação, descarte de aprovação obsoleta ou resolução de conversas enquanto esses campos não forem configurados e consultados novamente. Também não há evidência registrada de teste controlado que demonstre a recusa de push direto. A VTX-250 permanece em andamento para fechar essas lacunas. Qualquer alteração de proteção continua sujeita à aprovação A2 aplicável; este documento não autoriza mudança administrativa.

## Estado observado em 17/12/2026 (VTX-250)

Reverificação somente-leitura pela API sobre a `main` `8c412e63`, sem
nenhuma alteração administrativa:

- `main` com `protected: true`; ruleset 29515867 `Proteção da main`,
  `target: branch`, `enforcement: active`, aplicado a
  `refs/heads/main`, sem atores de bypass (`bypass_actors: []`) e
  `allow_auto_merge: false` no repositório.
- Regras ativas: bloqueio de exclusão, bloqueio de non-fast-forward,
  PR obrigatório (`allowed_merge_methods: merge, squash, rebase`) e
  checks obrigatórios `unittest`, `lint-python`, `qualidade` e
  `ci-required` com `strict_required_status_checks_policy: true`
  (branch precisa estar atualizada com a `main`).
- Lacunas que seguem abertas, sem maquiagem:
  `required_approving_review_count: 0`,
  `dismiss_stale_reviews_on_push: false`,
  `require_code_owner_review: false`,
  `require_last_push_approval: false` e
  `required_review_thread_resolution: false`. A revisão independente
  continua regra de processo, ainda não trava administrativa.
- O retrato versionado `.github/rulesets/protecao-main.json` divergia
  do ruleset vivo (nome `protecao-main`, escopo `~DEFAULT_BRANCH`,
  `allowed_merge_methods` só `squash` e
  `strict_required_status_checks_policy: false`) e foi reconciliado
  campo a campo com o estado observado acima. O arquivo é retrato
  conferido da configuração viva, não configuração-alvo nem mecanismo
  de aplicação: editá-lo não altera o GitHub, e a configuração-alvo
  (aprovação independente, descarte de aprovação obsoleta e resolução
  de conversas) segue na seção de portões desejados. O contrato em
  `tests/test_vtx250_protecao_main.py` fixa o retrato e as lacunas:
  se a configuração administrativa mudar, o teste falha até documento,
  retrato e evidência serem reconciliados na mesma entrega.
  Endurecimento na rodada watchdog das 20:20 do mesmo dia: o contrato
  compara o retrato inteiro com igualdade estrita de tipo e recusa
  mutações sintéticas (regra duplicada ou extra, chave ou parâmetro
  desconhecidos, campo invertido sem asserção anterior e contagem de
  aprovações como booleano), além de varrer documento e evidências
  contra reivindicação de portão ou de conclusão que o estado vivo
  não sustenta, sem sobrebloquear a prosa negada.
  Variantes na rodada watchdog das 01:20 de 18/12/2026, sobre a
  `main` `0808ffa4`, sincronizado em união sobre a `main`
  `5497da97`, reverificadas somente-leitura com as mesmas
  lacunas: negação ampla legitimando afirmação seguinte, sinônimos
  declarativos dos dois sentidos, valores por extenso, homóglifo e
  marcação escondendo a reivindicação e chave duplicada no JSON do
  retrato passavam; o mesmo contrato recusa as variantes, lê o
  retrato com JSON estrito e confere o diário de 2026-12-18, com
  evidência em
  `docs/evidencias/vtx-250-variantes-contrato-2026-12-18.md`.
  Continuidade da revisão na rodada das 02:35 do mesmo dia,
  sincronizada em união sobre a `main` atual e reverificada
  somente-leitura com as mesmas lacunas: status dado como
  concluído, valor depois de "vale"/"fixado em", merge automático,
  administrador no singular, bypass para administradores, ruleset
  em modo evaluate e negação antes de travessão/barra/parêntese
  também recusam no mesmo contrato, com o lote contraditório
  inteiro conferido por asserção.
  Follow-up na rodada watchdog das 06:50 do mesmo dia, sobre a
  `main` `5b9dd48a`, reverificado somente-leitura com as mesmas
  lacunas: coordenação com "ou"/"porque"/"ora"/"pois" e temporal
  depois de predicado completo legitimando a afirmação seguinte,
  identificador com dois-pontos/barra vertical/cerquilha/sinal
  de mais, conclusão dada como pronta/entregue, trava dada como
  ativada/em vigor/seguindo ativa, merge dado como apenas com
  aprovação ou dependente dela, valores por extenso além de
  três e em inglês, hexadecimal/octal com zero, booleano dado
  como enabled/ativado, dupla negação com "é falso que" e
  estado oposto dado como fato (isentos do ruleset, ruleset
  dado como suspenso, main dada como desprotegida, checks
  dados como opcionais) também
  recusam no mesmo contrato, sem sobrebloquear meta-negação
  com "ou que", prosa negada nem plano futuro, com evidência em
  `docs/evidencias/vtx-250-followup-coordenacao-2026-12-18.md`.
  Continuidade da revisão na rodada das 08:05, sincronizada em
  união sobre a `main` atual e reverificada somente-leitura com
  as mesmas lacunas: contraste sem vírgula legitimando a
  afirmação seguinte, conclusão com verbo no passado, trava
  dada como acionada ou habilitada, exigência de revisão dada
  como ativa, merge dado como só entrando com aprovação,
  valores "trinta"/"eleven", checks ou PR dados como
  dispensáveis e revisão dada como opcional também recusam no
  mesmo contrato, sem sobrebloquear meta-negação, prosa negada
  nem plano futuro.
  Follow-up na rodada watchdog das 08:35 do mesmo dia, sobre a
  `main` `1a473a3a` (merge do PR #775), sincronizado em
  união sobre a `main` `967a5304` (merge do PR #781),
  reverificado
  somente-leitura com as mesmas lacunas: contraste conclusivo
  sem vírgula legitimando a afirmação seguinte, meta-negação
  de negar, conclusão dada como tendo concluído ou marcada
  como concluída, separador do identificador com bullet, por
  cento, e-comercial ou interrogação, trava dada como
  implementada, implantada, configurada, no ar ou rodando,
  revisão dada como mandatória ou indispensável, merge dado
  como exigindo aprovação ou só acontecendo com ela, valores
  "sessenta"/"thirteen"/"twenty" e romano, booleano "y",
  automerge dado como ativo, push direto dado como rejeitado
  ou vedado, aprovações antigas dadas como invalidadas,
  resolução de conversas dada como obrigatória sem verbo,
  code owner no singular dado como precisando aprovar,
  aprovação dada como dispensada, administradores com carta
  branca, equipe com bypass e bypass dado como ligado também
  recusam no mesmo contrato, sem sobrebloquear meta-negação,
  prosa negada, configuração desejada nem plano futuro, com
  evidência em
  `docs/evidencias/vtx-250-followup-contraste-2026-12-18.md`.
  Correção do revisor independente na mesma rodada,
  sincronizada em união sobre a `main` pós-#774:
  contraste "na verdade"/"enfim", conclusão dada como não
  estando mais em andamento, separador do identificador com
  seção/parágrafo/seta/aspas, trava dada como em operação ou
  seguindo implementada, revisão dada como exigência ou
  pré-condição, merge dado como necessitando de aprovação,
  valores "duzentos"/"sixty" e romano além de IV, booleano
  "s"/"positivo", push direto dado como vetado, aprovações
  anteriores dadas como invalidadas, resolução de threads
  dada como obrigatória sem verbo, proprietário do código
  dado como precisando aprovar, administrador no singular
  com bypass e checks dados como dispensados também recusam
  no mesmo contrato, sem sobrebloquear meta-negação, prosa
  negada, configuração desejada nem plano futuro.
  Continuidade da revisão na rodada das 09:05, sincronizada
  em união sobre a `main` pós-#778: contraste "quer dizer",
  separador do identificador generalizado para qualquer
  pontuação ou símbolo, conclusão dada como dada por
  concluída ou como não sendo mais pendência, trava dada
  como já funcionando ou entrada em funcionamento, revisão
  dada como um requisito, merge dado como dependendo da
  aprovação ou só saindo com ela, valores
  "quatrocentos"/"quinhentos" e romano além de X, automerge
  dado como no ar, aprovações velhas dadas como descartadas,
  conversas tendo de estar resolvidas, owner do código dado
  como precisando aprovar, equipe dada como contornando a
  proteção ou isenta do ruleset, enforcement dado como off,
  protected dado como no/off/0 e checks/PR/revisão dados
  como desnecessários também recusam no mesmo contrato, sem
  sobrebloquear meta-negação, prosa negada, configuração
  desejada nem plano futuro.
  Redespacho da revisão na rodada das 09:50, sincronizado em
  união sobre a `main` pós-#792: revisão ou aprovação dada
  como obrigatória sem qualificador, checks ou PR dados como
  não exigidos, aprovações obsoletas dadas como apagadas e o
  inglês do mecanismo, trava dada como entrada em efeito, já
  surtindo efeito ou em pleno vigor, conclusão dada como não
  constando mais como pendente ou fora do backlog, merge sem
  aval ou só depois da aprovação, conversas ou threads
  abertas dadas como bloqueando, dono do código dado como
  quem aprova, push direto dado como não aceito e dupla
  negação com "não é mentira que" também recusam no mesmo
  contrato, sem sobrebloquear meta-negação, prosa negada,
  configuração desejada nem plano futuro.
  Follow-up do produtor na rodada das 09:50, frente
  liberada pelo merge do PR #784, reverificado
  somente-leitura com as mesmas lacunas: contraste "a
  saber"/"no fundo"/"vale ressaltar"/"cumpre notar"/"em
  última instância" legitimando a afirmação seguinte,
  conclusão dada como saída da fila de pendentes, trava
  dada como plenamente ativa ou em pleno funcionamento
  sem verbo, barreira administrativa e mecanismo de
  revisão dados como ativos, revisão prévia, por pares,
  peer review e code review dados como obrigatórios,
  aval ou visto do revisor dado como obrigatório,
  revisão dada como inegociável, merge dado como só com
  aval ou como mediante aprovação, nada dado como
  entrando na main sem aprovação, checks dados como
  meramente informativos ou como não bloqueando o
  merge, push na main e commit direto dados como
  recusados, aprovações dadas como expirando a cada
  push ou invalidadas por push novo, conversa aberta no
  singular dada como bloqueando, discussões e
  comentários dados como precisando ser resolvidos,
  dono do código dado como tendo de dar o aval, equipe
  e administradores dados como ignorando o ruleset ou
  fora dele, GitHub dado como mesclando sozinho,
  valores "thousand", romano além de X no campo e
  número com sublinhado, aprovação mínima de duas sem
  qualificador, booleano "liberado", enforcement dado
  como observação, ruleset dado como apenas observando,
  proteção dada como decorativa e protected dado como
  desligado também recusam no mesmo contrato, sem
  sobrebloquear meta-negação, prosa negada,
  configuração desejada nem plano futuro, com evidência
  em `docs/evidencias/vtx-250-followup-aval-2026-12-18.md`.
  Correção do revisor independente na mesma rodada, em
  união sem reversão sobre a main pós-#786: conclusão dada
  como saída da lista de pendências ou como dispensando
  acompanhamento, barreira de revisão e portão de
  aprovação dados como ativos, crivo e aval prévio dados
  como obrigatórios, merge dado como dependendo do aval,
  checks dados como meramente decorativos ou como podendo
  ser pulados, push na main dado como proibido, aprovação
  dada como expirando com novo push, conversas dadas como
  precisando ser resolvidas, aprovação do code owner dada
  como exigida, GitHub dado como mesclando automaticamente
  e main dada como não protegida também recusam no mesmo
  contrato, sem sobrebloquear prosa negada nem plano
  futuro. Redespacho da revisão na mesma rodada:
  conclusão dada como deixando de ser pendência ou como
  fora da fila, cláusula solta dada como concluída,
  barreira dada como de pé, trava dada como ativa sem
  qualificador, crivo, visto e sinal verde dados como
  obrigatórios, merge dado como aguardando aval, checks
  dados como desconsiderados, aprovações antigas dadas
  como caindo a cada push, discussões abertas dadas como
  impedindo, administradores dados como contornando o
  ruleset, GitHub dado como fazendo merge sozinho, peer
  review dado como obrigatório sem verbo e aprovação da
  última versão dada como exigida também recusam no mesmo
  contrato, sem sobrebloquear prosa negada nem plano
  futuro. Follow-up do produtor na rodada das 12:05:
  contraste sem vírgula em bom português legitimando a
  afirmação seguinte, conclusão dada como constando como
  concluída ou como baixa do backlog, trava dada como em
  plena vigência, crivo, filtro e peneira de revisão e
  trava e mecanismo de aprovação dados como ativos, aval e
  visto de terceiro, aprovação externa, revisão cruzada,
  anuência e parecer prévios dados como obrigatórios,
  merge dado como requerendo anuência, nenhum PR dado como
  mesclando sem aprovação, main dada como só aceitando PR
  aprovado, checks dados como meramente ilustrativos ou
  como podendo ser atropelados, ci-required e unittest
  dados como opcionais, commit direto dado como recusado,
  push na main dado como não aceito, aprovações dadas como
  anuladas ou resetadas a cada push, conversas dadas como
  obrigatórias de resolver, aprovação do proprietário dada
  como exigida, code owner dado como tendo de aprovar,
  bypass dado como existente para a equipe,
  administradores dados como furando o ruleset, GitHub
  dado como integrando sozinho, merge dado como
  automático, booleano dado como aberto, ruleset dado como
  em modo somente leitura, proteção dada como apenas
  simbólica e valores million e aprovação mínima de mil
  sem qualificador também recusam no mesmo contrato, sem
  sobrebloquear prosa negada nem plano futuro.
  Correção do revisor corretor independente na mesma
  rodada: contraste sem vírgula dado como legitimando a
  afirmação seguinte, conclusão dada como tida como
  concluída ou como fora do radar de pendências, crivo,
  filtro e peneira de revisão dados como ativos,
  consentimento prévio dado como obrigatório, parecer
  favorável e visto do revisor dados como condição do
  merge, main dada como só recebendo PR com aval, checks
  dados como decorativos, commit direto dado como barrado,
  commit novo dado como apagando as aprovações, inglês do
  owner approval mandatório, GitHub dado como mesclando
  por conta própria, ruleset dado como só observador ou
  como não impondo nada, proteção dada como só de fachada
  e valores dozen, approval count e required approvals
  também recusam no mesmo contrato, sem sobrebloquear
  prosa negada nem plano futuro, com a evidência do
  follow-up das 12:05 também na varredura.
  Redespacho da revisão na rodada das 12:35, sincronizado em
   união sem reversão sobre a main pós-#802: crivo de aprovação
   dado como valendo, anuência prévia dada como condição do
   merge, main dada como só recebendo código aprovado, checks
   dados como só enfeite e checks verdes dados como
   facultativos, aprovação antiga dada como sumindo a cada
   commit, conversas dadas como tendo de estar fechadas, owner
   dado como tendo de dar o ok, GitHub dado como fazendo merge
   automático, ruleset dado como só observação e o inglês
   read-only e only symbolic, required approvals com valor em
   inglês, PR dado como só entrando com visto do revisor e sem
   visto dado como não entrando, trava de aprovação dada como
   de pé e conclusão dada como saída do radar de pendências
   também recusam no mesmo contrato, sem sobrebloquear prosa
   negada nem plano futuro.
  Redespacho da revisão na rodada das 13:50, sobre a HEAD já
  sincronizada em união sobre a main pós-#802: crivo de revisão
  e filtro de aprovação dados como de pé, crivo administrativo
  dado como valendo, sem anuência prévia ou parecer favorável
  dado como não havendo merge, merge dado como só saindo com
  anuência ou parecer, PR dado como só entrando com anuência e
  sem parecer dado como não entrando, main dada como só
  recebendo código com aval, checks verdes dados como só
  enfeite, threads dadas como tendo de estar fechadas, dono do
  código dado como tendo de dar o ok, required approvals e
  approval count com valor em inglês depois de dois-pontos,
  exigência de anuência dada como ativa e consentimento prévio
  dado como condição do merge também recusam no mesmo contrato,
  sem sobrebloquear prosa negada nem plano futuro.
  Produtor nos bastidores na rodada watchdog das 13:20 de
  19/12/2026, sobre a main pós-#836 e reverificado somente-leitura
  com as mesmas lacunas: sinal verde dado como pré-requisito, ausência
  do ok do revisor dada como PR parado, aprovação de terceiro dada
  como indispensável, GitHub dado como só liberando o botão de
  merge depois da aprovação, merge dado como travado até alguém
  aprovar, aval prévio dado como condição sine qua non, trava de
  aprovação dada como já de pé, necessidade de aprovação dada
  como fato para mesclar e o inglês do mecanismo também recusam
  no mesmo contrato, sem sobrebloquear prosa negada nem plano
  futuro, com evidência em
  `docs/evidencias/vtx-250-necessidade-ingles-watchdog-1320-2026-12-19.md`.
  Revisor corretor independente do PR #839 em 19/12/2026,
  reverificado somente-leitura com as mesmas lacunas: variantes
  restantes da mesma classe (necessidade e inglês dados como
  fato, botão dado como desabilitado até aprovar, ausência de
  aval dada como merge não saindo) também recusam no mesmo
  contrato, sem sobrebloquear prosa negada nem plano futuro,
  com evidência na mesma nota.
- Fechar a VTX-250 exige decisão A2 do Samuel para ativar aprovação
  mínima de ao menos uma revisão, descarte de aprovações obsoletas,
  resolução de conversas e revisão de dono de código, junto com a
  identidade distinta do revisor (VTX-227) e a ativação do
  `require_code_owner_review` registrada na VTX-172; sem identidade
  distinta, autor e dono são a mesma conta e a trava bloquearia todo
  PR. Depois da ativação, falta ainda a evidência observável de recusa
  de push direto em teste controlado e autorizado, que não foi
  ensaiado. Até lá a VTX-250 permanece `em andamento` como parcial
  nomeada.

## Verificação

Após cada alteração de proteção:

1. Consultar `GET /repos/SamAlencar/vtx-core/branches/main` e o ruleset aplicado à `refs/heads/main`.
2. Confirmar que o enforcement está ativo e que PR obrigatório, checks, quantidade mínima de aprovações, descarte de aprovações obsoletas e resolução de conversas correspondem à política aprovada.
3. Confirmar checks verdes na HEAD exata do PR.
4. Executar teste controlado e autorizado de tentativa de push direto, sem contornar a proteção nem alterar a `main`; registrar o resultado observável. Se o teste não puder ser feito com segurança, registrar a limitação, sem declarar o comportamento comprovado.
5. Registrar data, endpoint, identificador do ruleset e resultado no diário. Divergência entre desenho e configuração vira tarefa, não ajuste silencioso.

O check agregado `ci-required` evita depender de uma lista mutável de contextos de jobs. O evento `push` da workflow de CI fica restrito à `main`, enquanto PRs continuam executando pelo evento `pull_request`. A confirmação do check em um SHA não comprova, por si só, que as regras administrativas estejam exigindo revisão.

## Marcos de aprovação: PR, release e produção

| Marco | Condição verificável | Autoridade / evidência |
|---|---|---|
| Abrir PR | Escopo, risco, critérios de aceite e testes descritos; nenhuma credencial ou dado pessoal no diff | Produtor registra no PR |
| Integrar na `main` | CI verde e revisão independente aprovada na HEAD exata; conversas tratadas | Verificador autorizado registra o veredito e executa o merge; produtor não mescla o próprio PR |
| Preparar release | Versão/artefato identificável, notas de mudança, checklist e plano de rollback; validação em preview/staging quando aplicável | Responsável técnico registra evidências; isso não autoriza publicação |
| Publicar em produção | Aprovação explícita do Samuel antes de deploy, domínio/DNS, loja ou outra publicação externa | A2 individual do Samuel, registrada conforme a governança; silêncio não aprova |
| Encerrar release | Smoke test pós-publicação, monitoramento inicial e rollback disponível; incidentes seguem o runbook | Responsável operacional registra resultado e escala desvios |

**Fronteira importante:** merge na `main` não é release nem autorização para produção. Revisão técnica, check verde, etiqueta ou aval delegado para merge não substituem a aprovação A2 do Samuel para publicar. Esta regra vale também quando a hospedagem oferece deploy automático após merge: o gatilho técnico deve permanecer desativado até a aprovação aplicável.

## Referências normativas

- [Governança e aprovações](governanca-e-aprovacoes.md): classificação A0–A3 e ações A2.
- [Porta para produção](porta-para-producao.md): CI, revisão cruzada e classe de risco.
- [Runbook de incidentes](../operacao/incidentes.md): contenção, recuperação e encerramento.
