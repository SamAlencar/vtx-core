# Evidência — VTX-092: fila de aprovações e registro de decisões

Data: 2026-12-16. Produtor: subagente de Devi, área disjunta das
frentes do ChatGPT VTX-091/147/187/302/261 e do PR #612. Somente
dado sintético; sem A2 novo, custo, publicação, segredo ou dado
real. Produtor não mescla nem revisa o próprio PR.

## Aceite

Backlog mestre (`backlog/projeto.yaml`, main `be431a0d`): VTX-092,
"Interface web: fila de aprovações e registro de decisões",
entregável `vtx-acompanhamento/web/`, notas "Links para aprovar no
GitHub; sem ações na plataforma", dependência VTX-096 (código
mesclado, publicação parcial nomeada).

## Entrega

- Implementação: `SamAlencar/vtx-acompanhamento` PR #12, branch
  `feat/vtx-092-fila-aprovacoes-decisoes`, HEAD do produtor
  `6057bfab66684a1b34c19a9e5bdef92f402e9d11` sobre a main
  `beeaec43`; revisor independente sincronizou sequencialmente
  com a main `8d9e586d` (VTX-091) gerando a HEAD final
  `26f2c730f26153814a313827cf8d849be946c78a`, CI
  `preview-and-generator-tests` **success** nessa HEAD exata,
  veredito no comentário 7793745854 e merge `merged=true`
  `c2324aec8c873b35ddf7cd313067e18527c436b8`.
- Aba **Aprovações e decisões**: fila aguardando (decisão do gestor
  A2 e PR para aprovar) com contexto, opções, recomendação,
  prioridade, projeto, tarefa, papel solicitante e data, ordenada
  por prioridade e pedido mais antigo, com filtros por tipo/projeto
  e busca; registro de decisões aprovada/recusada/adiada com
  contexto, opção escolhida e justificativa.
- Sem ações na plataforma: nenhum botão de aprovar/recusar/
  registrar e nenhuma escrita; links para o PR/issue do GitHub.
  Validação fail-closed (`web/aprovacoes-logica.js`) só aceita
  `https://github.com/<owner>/<repo>/(pull|issues)/<n>`, sem
  credencial, query ou fragmento.
- Fixture sintética `data/aprovacoes.synthetic.json`, contrato
  `docs/contrato-aprovacoes-decisoes.md` e evidência
  `painel/EVIDENCIA-VTX-092.md` no repositório de acompanhamento.

## Evidência executada

- `node --check` nos dois módulos novos: OK.
- `node --test tests/aprovacoes.test.mjs`: 7/7 (validação,
  ordenações, filtros, URL segura com 9 recusas, 12 casos
  fail-closed, fila vazia).
- Simulação de renderização com DOM mínimo e `fetch` da fixture:
  aguardando 3 (2 A2), 3 decisões registradas, espera máxima
  2 dia(s), 3 cartões na fila, 3 no registro, 6 links do GitHub.
- CI do PR #12 verde na HEAD exata (suíte Python completa,
  gerador e testes Node).
- Ruff local: não instalado neste ambiente (declarado); o CI do
  vtx-core valida lint e testes deste PR de reconciliação.
- ROADMAP: regenerado pelo revisor com o gerador oficial
  `scripts/gerar_roadmap.py` após sincronização com a main
  (paridade byte a byte conferida contra a main antes da
  mudança); contagem 37 → 36 pendentes.

## Declaração de reuso

Reaproveita a estrutura de abas e o padrão lógica-pura + testes
Node da aba de métricas de uso (VTX-076), o DOM seguro e a
fronteira somente-leitura da VTX-096 e o formato de decisão do
registro oficial `backlog/decisoes.yaml` (pedido, contexto,
opções, resultado, evidência). Nenhuma dependência nova, nenhum
código copiado de fora do repositório.

## Limites nomeados

- Publicação protegida e teste negativo sem login: VTX-096,
  parcial nomeada, dono Samuel (cartão da escrita na Cloudflare).
  Esta entrega não publica nada.
- Fila com dado real: só atrás do Access, gerada de
  `backlog/decisoes.yaml` e dos PRs abertos; nesta etapa, somente
  fixture sintética, como determinado no despacho.
- Sobreposição mínima com o PR #11 da VTX-091 em `web/index.html`
  e `web/styles.css`: resolvida na sincronização sequencial do
  revisor (atividade/handoffs preservados, estilos unidos), sem
  duplicar aquela frente.
- O registro oficial continua sendo `decisoes.yaml` e o GitHub; a
  tela é leitura, não fonte da verdade.
