# Porta para produção: CI com autofix, revisão cruzada e revisão humana por risco

> VTX-222 · Fase F1 · Processo. O caminho que um PR percorre até o merge (e, em projeto de cliente, até produção), com o peso da revisão proporcional ao risco. Vale para o vtx-core e para os repositórios de cliente. Regra geral de aprovação: [governança](governanca-e-aprovacoes.md). Topologia de quem revisa: [topologia-de-agentes.md](topologia-de-agentes.md).

## 1. Três portões, nesta ordem

1. **CI verde** com autofix do próprio agente (§2).
2. **Revisão cruzada por IA** com contexto limpo e veredito na HEAD exata (§3).
3. **Revisão humana calibrada por risco**, mais smoke test em staging quando a classe pede (§4).

A política operacional acordada é que PRs aprovados e com todos os portões verdes sejam integrados automaticamente; agentes não executam merge manual, não chamam a API de merge e não usam `scripts/mesclar_pr.sh`. **Estado verificado em 13/12/2026:** a API do repositório retornou `allow_auto_merge=false`, `main.protected=false` e nenhum ruleset (`[]`). Portanto, o auto-merge não está habilitado/comprovado neste repositório e PRs aprovados podem permanecer abertos. A configuração administrativa necessária está pendente na VTX-250. Até que seja comprovada, registrar o bloqueio e aguardar; não contornar com merge manual.

Limitações do portão, nesta versão:

- Sys (autor) e Tzu (revisor) publicam com a mesma conta GitHub (`SamAlencar`). Filtrar o comentário por `user.login` não autentica o revisor. O script só aceita o formato do revisor, com a HEAD exata na primeira linha: `` **Veredito: <texto>** (HEAD `<sha>`) ``. O autor nunca escreve linha de Veredito. Separar a identidade do revisor (conta própria ou GitHub App) é a [VTX-227](../../backlog/projeto.yaml).
- O caráter sensível depende só da etiqueta "precisa do Samuel" no momento do merge. Se ela for removida, o script passa a exigir apenas **Aprovado**.

## 2. CI com autofix

- Antes de abrir o PR, o agente roda localmente o que o CI roda. No vtx-core: `pip install -e ".[dev]"`, `ruff check --fix core scripts tests`, `mypy core/vtx_ifc`, `python -m unittest discover -s tests`, `python scripts/validar_backlog.py`, `python scripts/verificar_links.py` e o markdownlint (`npm ci --ignore-scripts --prefix scripts/markdownlint && scripts/markdownlint/node_modules/.bin/markdownlint-cli2`, VTX-181). O CI só verifica (`ruff check` e `mypy`, sem `--fix`).
- CI vermelho: quem abriu o PR lê o log (`gh run view <id> --log-failed`), corrige na mesma branch e espera de novo. Até **3 tentativas**; na quarta, para, registra no PR o que tentou e escala ao orquestrador.
- O autofix é feito pelo agente, não por um bot de CI com permissão de escrita (isso seria `contents: write` no workflow, mudança sensível).
- Nunca "consertar" CI apagando teste, baixando limiar ou pulando check. Se o teste estiver errado, isso vai explícito na descrição do PR.

## 3. Revisão cruzada por IA

- O revisor deve ser outra identidade autenticada no GitHub, com contexto limpo (lê diff, descrição, CI e documentos citados, não a conversa de quem escreveu) e, quando possível, modelo diferente do autor.
- A identidade pretendida para revisão automatizada é `tzu-vtx`; porém, em 13/12/2026 não havia reviewer efetivamente solicitado/confirmado pela API e não há evidência de review autenticado dessa App. Comentário do autor mencionando `@tzu-vtx` não autentica o revisor e não conta como aprovação.
- O veredito deve aparecer como review autenticado na HEAD exata: **Aprovado**, **Aprovado com ressalvas** ou **Mudanças necessárias**, com achados por arquivo/linha. Comentário de issue pode complementar, mas não substitui o review autenticado.
- O veredito vale apenas para o commit revisado. Push novo, inclusive rebase, exige novo review na HEAD final.
- **Aprovado com ressalvas:** o autor corrige os bloqueantes e solicita nova revisão. Somente **Aprovado** na HEAD final libera o PR para o fluxo de integração; ressalva não bloqueante vira tarefa de acompanhamento.
- A revisão independente não substitui aprovação A2 do Samuel. Gastos, credenciais, permissões, dados pessoais, comunicação externa e produção exigem a aprovação humana definida na governança.
- Autor e revisor nunca são a mesma identidade/sessão. Aprovar o próprio trabalho é A3.

## 4. Classes de risco

| Classe | Exemplos | Portões para o merge | Antes de produção (cliente) |
|---|---|---|---|
| **Trivial** | Erro de digitação, status de backlog, ROADMAP regerado, link | CI verde + veredito do revisor | — |
| **Normal** | Documento de processo, código com teste, template sem workflow | CI verde + veredito do revisor | Preview verde |
| **Sensível** | Workflow de CI, permissões, ferramentas de agente, segredos, dependência ou skill nova, regra de governança | CI verde + review independente autenticado + aprovação A2 explícita do Samuel quando aplicável | Preview verde + smoke test |
| **Crítica** | Produção de cliente, dado pessoal, pagamento, migração de banco, auth | CI verde + review independente autenticado + aprovação A2 explícita do Samuel | Smoke test em staging e deploy em produção com A2 |

- Na dúvida entre duas classes, vale a mais alta (mesma regra da governança).
- O aval delegado ao Tzu cobre o merge de PRs e mudanças de permissões, acessos e ferramentas de agente no repositório; não cobre deploy em produção, dinheiro e gasto, comunicação externa/clientes nem dados pessoais, que pertencem ao Samuel (regra definitiva).
- **Trivial sem revisor** (merge só com CI verde) fica **adiado**: todo PR exige review independente autenticado até que a política seja formalmente alterada. A aprovação A2 do Samuel continua obrigatória para as classes definidas na governança.
- **Smoke test:** o mínimo que prova que o sistema sobe e o caminho principal responde (abrir a página inicial, chamar o endpoint de saúde, fazer login de teste). Fica no runbook do projeto e roda no preview ou no staging, nunca contra dado real de cliente.

## 5. Exemplo

PR que adiciona um job ao `.github/workflows/testes.yml`: classe sensível. O agente roda os testes, abre o PR, aguarda CI e review independente autenticado na HEAD exata; quando o job altera permissões ou outra área A2, aguarda aprovação explícita do Samuel. A política desejada é integração automática após os portões, mas, enquanto `allow_auto_merge=false` e a proteção de branch estiver desabilitada, o PR permanece aberto. Nenhum agente faz merge manual.

## 6. Checklist

- [ ] Verificação local feita antes de abrir o PR
- [ ] CI verde na HEAD final, sem teste removido nem limiar baixado
- [ ] Veredito do revisor na HEAD final (depois de ressalvas, veredito novo nessa HEAD)
- [ ] Classe de risco declarada na descrição do PR; etiqueta "precisa do Samuel" quando sensível ou crítica, com veredito «Aprovado (aval do Samuel delegado ao Tzu)» na HEAD final
- [ ] Smoke test em preview ou staging quando a classe pede

## Fontes

- Google, "Code Review Developer Guide": https://google.github.io/eng-practices/review/
- DORA, capacidade "Code maintainability" e lotes pequenos: https://dora.dev/capabilities/
- GitHub Docs, proteção de branch (indisponível em repositório privado no plano Free): https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches
