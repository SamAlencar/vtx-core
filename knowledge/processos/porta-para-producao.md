# Porta para produção: CI com autofix, revisão cruzada e revisão humana por risco

> VTX-222 · Fase F1 · Processo. O caminho que um PR percorre até o merge (e, em projeto de cliente, até produção), com o peso da revisão proporcional ao risco. Vale para o vtx-core e para os repositórios de cliente. Regra geral de aprovação: [governança](governanca-e-aprovacoes.md). Topologia de quem revisa: [topologia-de-agentes.md](topologia-de-agentes.md).

## 1. Três portões, nesta ordem

1. **CI verde** com autofix do próprio agente (§2).
2. **Revisão cruzada por IA** com contexto limpo e veredito na HEAD exata (§3).
3. **Revisão humana calibrada por risco**, mais smoke test em staging quando a classe pede (§4).

**Fase atual — desenvolvimento excepcional do repositório-base (decisão do Samuel em 13/12/2026):** o produtor não integra o próprio PR; o verificador autorizado pelo Samuel sincroniza a branch, confere CI verde e revisão aprovada na HEAD exata e realiza o merge. **Fase futura — operação com clientes:** valem as regras mais restritivas de integração automática e revisão autenticada por identidade diferente, quando essa fase começar. **Estado administrativo verificado em 15/12/2026:** `allow_auto_merge=false`, `main.protected=true` e ruleset `29515867` ativo na `main`. Ele exige PR e checks `unittest`, `lint-python`, `qualidade` e `ci-required`, e bloqueia exclusão/non-fast-forward; ainda exige zero aprovações (`required_approving_review_count=0`) e não exige resolução de conversas (`required_review_thread_resolution=false`). O endpoint de detalhes de proteção não está acessível à integração e a recusa de push direto não foi ensaiada. VTX-250 permanece parcial; esta entrega não altera configurações administrativas.

Limitações do portão, nesta versão:

- Na fase atual, autor e revisor publicam com a mesma conta GitHub; a revisão é o veredito registrado na HEAD exata por sessão diferente da produtora, e o autor nunca escreve a linha de veredito. O mecanismo da VTX-227 está pronto em `scripts/mesclar_pr.sh`: com `VTX_REVISOR_LOGINS` configurada (logins separados por vírgula, incluindo login de GitHub App com sufixo `[bot]`), só conta veredito de identidade listada e distinta do autor do PR; outra identidade, o próprio autor mesmo se listado, ou login inválido na configuração recusam o merge. Sem a variável, o script avisa explicitamente que vale a fase atual sem identidade distinta — nunca em silêncio — e só aceita veredito liberador do usuário autenticado que executa o portão, distinto do autor: autor e terceiro qualquer nunca liberam, mesmo no formato exato. Com `VTX_EXIGIR_IDENTIDADE_REVISOR=1` (modo de ativação), a ausência da allowlist recusa o merge em vez de cair para a fase atual, e allowlist só com o autor é recusada como erro de configuração. Com a allowlist configurada, review formal da identidade revisora (`APPROVED`/`CHANGES_REQUESTED` com `commit_id` igual à HEAD exata) entra na mesma fila de vereditos que o comentário no formato, ordenada pelo instante do veredito (edição de comentário vale na posição da edição); aprovação formal não substitui o aval delegado em PR sensível. Sinais conflitantes ou ambíguos nunca liberam o merge: a linha de veredito vale no formato exato `` **Veredito: <texto>** (HEAD `<sha>`) `` na primeira linha (texto fora dele recusa a liberação, sem esconder bloqueio), review `CHANGES_REQUESTED` com linha liberadora no corpo vale como mudanças necessárias, bloqueio explícito em qualquer linha do corpo (indentado, citado, em lista/checkbox/tabela/cabeçalho, caixa alta, negrito em outra grafia ou só no valor, sem negrito nenhum, em HTML, com invisível/BOM partindo a palavra, sem HEAD ou com HEAD em caixa alta; só sinal com todas as HEAD citadas antigas é ignorado), PR em rascunho ou com base fora da `main`, e etiqueta sensível em qualquer caixa continua exigindo o aval delegado, veredito negativo em review `COMMENTED` bloqueia em qualquer fase (sem que `COMMENTED` liberador libere), empate de instante entre liberação e bloqueio bloqueia e checks só `skipping` não liberam. Comentário liberador editado não libera — a API expõe o login de quem criou o comentário, não de quem o editou, então edição posterior pode trocar o texto mantendo a identidade aparente do revisor; veredito novo se publica em comentário novo, e bloqueio editado continua bloqueando na posição da edição. Bloqueio explícito em link, código inline, itálico, entidade/fullwidth no separador ou meio de linha também bloqueia (só HEAD antiga citada segue ignorada), sinal sem instante válido (inclusive data fora do calendário) recusa em vez de ordenar antes da aprovação, todos os sinais do corpo são varridos (dois na mesma linha, separador `=`/`;`/nenhum antes de valor de veredito, entidade HTML sem ponto e vírgula, homoglifo/combinante na palavra, valor na linha seguinte e negação entre parênteses depois de valor liberador bloqueiam), etiqueta sensível com invisível, espaço Unicode ou espaços duplos continua exigindo o aval, e o portão só integra `SamAlencar/vtx-core`, com metadados do PR íntegros (tipos conferidos) e os checks obrigatórios do ruleset 29515867 por nome (`unittest`, `lint-python`, `qualidade`, `ci-required`) em pass/SUCCESS, sem duplicado contraditório nem bucket/state divergentes. Bloqueio com qualificador (`Veredito final:`, `Veredito do revisor:`), plural, fechamento de negrito, acento precomposto ou invisível novo (tag, braille) também bloqueia, sem sobrebloquear prosa que só menciona o veredito nem bloqueio só de HEAD antiga; sinal com identidade ausente/malformada, estado de review fora do conjunto da API ou corpo não-texto nunca some da fila (`DISMISSED`/`PENDING` seguem fora); instante futuro ou cronologia invertida não ordena a favor da liberação; etiqueta sensível com combinante, pontuação, hífen ou excedente de homóglifo após palavra da etiqueta continua exigindo o aval delegado e login de autor/executor malformado recusa. Qualificador longo/com nº/colchetes/guillemets/barra/vírgula/itálico/HTML e etiqueta fullwidth/tab/quebra/prefixo/sufixo/pontuação/barra/math-bold/circled e qualificador aninhado/longo/【】/?!~…/&+@/apóstrofo também não escondem o bloqueio nem dispensam o aval (follow-up do PR #746), sem sobrebloquear prosa, HEAD antiga nem etiqueta distinta. Correção do revisor do PR #763: parênteses/colchetes longos tokenizados (abertura solta, até 128 tokens), 〚〛/⁽⁾/⦅⦆, separadores fracos /•·→» só com valor de veredito, símbolos # $ % no qualificador e etiqueta em math-italic/sans/monospace/double-struck/fraktur/parenthesized e afins também não escondem nem dispensam, sem sobrebloquear prosa nem etiqueta distinta. Continuação da revisão do PR #763: qualificador com mais de 128 tokens (sem teto de tokens; 513+ também bloqueia), colchetes 〈〉/《》/〔〕/⟦⟧/⟪⟫/❨❩/⦃⦄, separadores fracos ^ \ " ' ` _ * + & @ # $ % e de colchete só com valor de veredito, símbolos ^ \ " ' ` no qualificador e etiqueta em small caps/sobrescrito/regional também não escondem nem dispensam, sem sobrebloquear prosa nem etiqueta distinta negada. Revisão independente rodada 05:20 do PR #763: separadores fracos fullwidth/geométricos, colchetes novos como token solto, símbolos no qualificador, aspas-colchete e etiqueta subscrita também não escondem nem dispensam, sem sobrebloquear prosa com separador fraco. Revisão independente rodada 06:50 do PR #763: separador fraco genérico (qualquer símbolo só bloqueia com valor de veredito), token de qualificador genérico, bloqueio sem separador e etiqueta com homóglifo cirílico/grego/armênio/IPA também não escondem nem dispensam, sem sobrebloquear prosa nem etiqueta distinta negada. Revisão independente rodada 08:05 do PR #763: etiqueta com homóglifo maiúsculo cirílico/grego/armênio, marca envolvente combinante e variantes latinas/gregas/cirílicas (i sem ponto, s longo, sigma final, ghe, ye) também não dispensa o aval, sem sobrebloquear etiqueta distinta negada. Homóglifo latino/IPA restante na etiqueta também não dispensa o aval (revisão rodada 12:05 do PR #763), sem sobrebloquear etiqueta distinta negada. Dígito/símbolo como letra e homóglifo restante na etiqueta também não dispensam o aval (revisão rodada 13:50 do PR #763). Valor de bloqueio fora da lista (mudancas sem cedilha, rejeitado/indeferido/desaprovado/vetado, changes requested, substantivo, feminino/plural) com separador fraco ou sem separador e etiqueta com sigma/weierstrass/estimated/armênio restante/mtavruli também não escondem nem dispensam o aval (revisão watchdog 20:35 do PR #763), sem sobrebloquear prosa nem etiqueta distinta negada. Etiqueta com letra duplicada dentro da palavra também não dispensa o aval (revisão watchdog 22:20 do PR #763), sem sobrebloquear etiqueta distinta negada. A ativação depende de Samuel criar/configurar a conta ou GitHub App do revisor e definir as variáveis no ambiente (decisão A2/conta, roteiro no §3); nenhuma conta foi criada por esta entrega, e a VTX-227 segue parcial até essa ativação com evidência real. Comentário do autor mencionando um revisor não conta como revisão.
- A aprovação A2 do Samuel continua obrigatória para decisões de escopo, gastos, credenciais, permissões, dados pessoais, comunicação externa e produção, conforme a [governança](governanca-e-aprovacoes.md). O review técnico não substitui esse aceite.

## 2. CI com autofix

- Antes de abrir o PR, o agente roda localmente o que o CI roda. No vtx-core: `pip install -e ".[dev]"`, `ruff check --fix core scripts tests`, `mypy core/vtx_ifc`, `python -m unittest discover -s tests`, `python scripts/validar_backlog.py`, `python scripts/verificar_links.py` e o markdownlint (`npm ci --ignore-scripts --prefix scripts/markdownlint && scripts/markdownlint/node_modules/.bin/markdownlint-cli2`, VTX-181). O CI só verifica (`ruff check` e `mypy`, sem `--fix`).
- CI vermelho: quem abriu o PR lê o log (`gh run view <id> --log-failed`), corrige na mesma branch e espera de novo. Até **3 tentativas**; na quarta, para, registra no PR o que tentou e escala ao orquestrador.
- O autofix é feito pelo agente, não por um bot de CI com permissão de escrita (isso seria `contents: write` no workflow, mudança sensível).
- Nunca "consertar" CI apagando teste, baixando limiar ou pulando check. Se o teste estiver errado, isso vai explícito na descrição do PR.

## 3. Revisão cruzada por IA

- O revisor é sessão diferente da produtora, com contexto limpo (lê diff, descrição, CI e documentos citados, não a conversa de quem escreveu) e, quando possível, modelo diferente do autor. Na fase atual ele publica com a mesma conta GitHub; o mecanismo de identidade própria da VTX-227 (`VTX_REVISOR_LOGINS` em `scripts/mesclar_pr.sh`) está pronto e testado, mas a ativação aguarda a conta/GitHub App do revisor configurada por Samuel.
- O veredito é registrado na HEAD exata: **Aprovado**, **Aprovado com ressalvas** ou **Mudanças necessárias**, com achados por arquivo/linha. Com `VTX_REVISOR_LOGINS` configurada, o portão só aceita o veredito da identidade revisora listada e distinta do autor (VTX-227), seja comentário no formato, seja review formal na HEAD exata; na fase futura de operação com clientes, essa configuração é obrigatória e o ambiente do verificador roda com `VTX_EXIGIR_IDENTIDADE_REVISOR=1`.
- O veredito vale apenas para o commit revisado. Push novo, inclusive rebase, exige novo review na HEAD final.
- **Aprovado com ressalvas:** o autor corrige os bloqueantes e solicita nova revisão. Somente **Aprovado** na HEAD final libera o PR para o fluxo de integração; ressalva não bloqueante vira tarefa de acompanhamento.
- A revisão independente não substitui aprovação A2 do Samuel. Gastos, credenciais, permissões, dados pessoais, comunicação externa e produção exigem a aprovação humana definida na governança.
- Autor e revisor nunca são a mesma sessão. Aprovar o próprio trabalho é A3. O produtor não integra o próprio PR; na fase atual, quem mescla é o verificador autorizado pelo Samuel, após CI verde e veredito aprovado na HEAD exata.

### Ativação da identidade do revisor (VTX-227) — roteiro da decisão A2

O mecanismo está pronto e testado; falta só a identidade real, que é
decisão e ato de Samuel (conta/credencial, classe A2), junto com a
VTX-172 (revisão obrigatória/CODEOWNERS) e a VTX-250 (portões do
ruleset). Nenhum agente cria conta, identidade ou credencial por conta
própria, nem altera ruleset/proteção.

Opções para a identidade, com o trade-off que decide:

| Opção | A favor | Contra / conferir na ativação |
| --- | --- | --- |
| Conta de usuário dedicada do revisor | Aprovação formal e CODEOWNERS sem ambiguidade; login entra direto em `VTX_REVISOR_LOGINS` e no CODEOWNERS da VTX-172 | Mais uma conta para guardar (2FA, e-mail, recuperação); conferir os termos vigentes do GitHub para conta de automação |
| GitHub App próprio (login `nome[bot]`) | Token de instalação curto, sem senha de conta; o portão já aceita o sufixo `[bot]` | Conferir se aprovação de App conta para o ruleset e se login `[bot]` pode ser dono no CODEOWNERS; se não puder, o App não fecha a VTX-172 sozinho |

Recomendação registrada: conta dedicada, porque fecha VTX-227 e
VTX-172 com a mesma identidade e sem depender de comportamento de bot
no ruleset. A decisão é de Samuel; o roteiro abaixo vale para as duas.

Ordem de ativação (a ordem importa para não travar o fluxo):

1. Samuel cria a identidade, ativa 2FA e convida como colaboradora com
   escrita no repositório — sem administração. Permissões mínimas do
   papel: comentar e revisar PR (`pull requests: write`); escrita em
   conteúdo só se essa identidade também for corrigir PR em revisão.
2. Credencial (token fine-grained restrito ao repositório, com prazo)
   guardada no cofre já decidido (Bitwarden); nunca em chat, prompt,
   commit ou variável versionada. Login é público e não é segredo.
3. No ambiente do verificador: `VTX_REVISOR_LOGINS=<login>` e
   `VTX_EXIGIR_IDENTIDADE_REVISOR=1`. A partir daí, configuração
   perdida recusa o merge em vez de voltar à fase atual em silêncio.
4. Ensaio em PR de teste: veredito de outra identidade recusado,
   veredito da identidade revisora na HEAD exata aceito (comentário e
   review formal), autor na allowlist recusado. Registrar a evidência
   de aceite/recusa — é ela que fecha o aceite da VTX-227.
5. Só depois do ensaio verde, VTX-172/VTX-250: ativar aprovação
   obrigatória e revisão de dono no ruleset. Ativar antes da
   identidade existir bloquearia todo PR, porque autor e dono seriam
   a mesma conta.
6. Reversão, se travar: remover `VTX_EXIGIR_IDENTIDADE_REVISOR` volta
   à fase atual com aviso; ruleset e convite só Samuel altera; token
   revogado no GitHub e no cofre encerra a identidade.

## 4. Classes de risco

| Classe | Exemplos | Portões para o merge | Antes de produção (cliente) |
|---|---|---|---|
| **Trivial** | Erro de digitação, status de backlog, ROADMAP regerado, link | CI verde + veredito do revisor | — |
| **Normal** | Documento de processo, código com teste, template sem workflow | CI verde + veredito do revisor | Preview verde |
| **Sensível** | Workflow de CI, permissões, ferramentas de agente, segredos, dependência ou skill nova, regra de governança | CI verde + revisão independente na HEAD exata + aprovação A2 explícita do Samuel quando aplicável | Preview verde + smoke test |
| **Crítica** | Produção de cliente, dado pessoal, pagamento, migração de banco, auth | CI verde + revisão independente na HEAD exata + aprovação A2 explícita do Samuel | Smoke test em staging e deploy em produção com A2 |

- Na dúvida entre duas classes, vale a mais alta (mesma regra da governança).
- **Trivial sem revisor** (merge só com CI verde) fica **adiado**: todo PR exige revisão independente na HEAD exata; na fase futura, review autenticado por identidade diferente (VTX-227). A aprovação A2 do Samuel continua obrigatória para as classes definidas na governança.
- **Smoke test:** o mínimo que prova que o sistema sobe e o caminho principal responde (abrir a página inicial, chamar o endpoint de saúde, fazer login de teste). Fica no runbook do projeto e roda no preview ou no staging, nunca contra dado real de cliente.

## 5. Exemplo

PR que adiciona um job ao `.github/workflows/testes.yml`: classe sensível. O agente roda os testes, abre o PR, aguarda CI e revisão independente na HEAD exata; quando o job altera permissões ou outra área A2, aguarda aprovação explícita do Samuel. Na fase atual, o verificador autorizado mescla após os portões; o ruleset ativo exige PR e checks, mas ainda não exige aprovação nem resolução de conversas (VTX-250), e `allow_auto_merge=false` permanece desabilitado. Na fase futura com clientes, a integração automática dependerá de `allow_auto_merge` habilitado e review autenticado por identidade diferente (VTX-227), além dos demais portões.

## 6. Checklist

- [ ] Verificação local feita antes de abrir o PR
- [ ] CI verde na HEAD final, sem teste removido nem limiar baixado
- [ ] Revisão independente na HEAD final (depois de ressalvas, veredito novo nessa HEAD); identidade diferente é meta futura (VTX-227)
- [ ] Fase atual: merge pelo verificador autorizado após os portões; fase futura: auto-merge/merge queue habilitado e elegibilidade confirmada
- [ ] Classe de risco declarada na descrição do PR; etiqueta "precisa do Samuel" quando sensível ou crítica, com aprovação A2 explícita do Samuel quando exigida
- [ ] Smoke test em preview ou staging quando a classe pede

## Fontes

- Google, "Code Review Developer Guide": https://google.github.io/eng-practices/review/
- DORA, capacidade "Code maintainability" e lotes pequenos: https://dora.dev/capabilities/
- GitHub Docs, proteção de branch e regrasets (configuração deve ser verificada no repositório atual): https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches
