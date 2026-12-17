# VTX-096 — preparação verificável do teste negativo (2026-12-17)

## Estado

Parcial nomeada, não concluída. Mestre (main `de2cad43`): VTX-096
`em andamento`, entregável `vtx-acompanhamento/web/`, depende de
VTX-095 concluída (A2-2026-008). Código somente com fixture
sintética mesclado no `vtx-acompanhamento` PR #9 (merge
`6879a358`); evidência anterior em
`docs/evidencias/vtx-095-096-interface-web-2026-12-16.md`. Falta a
publicação protegida na Cloudflare (cartão da escrita agrupada
expirado sem resposta, dono Samuel) e o teste negativo sem login
para fechar. Nesta rodada nenhuma escrita na Cloudflare foi feita
nem cartão gerado, por determinação do despacho.

## Entrega executável sem Samuel/Cloudflare

`SamAlencar/vtx-acompanhamento` PR #19, HEAD
`3954fb9bf68e9360208324cc2aa59aa51471ce0e` sobre main `3c2dcbb1`,
CI `preview-and-generator-tests` success nessa HEAD (run
`50011030842`), aprovado como parcial nomeada pelo revisor
independente (veredito comentário `7800111948`) e mesclado
`merged=true` (merge `06e740ce0f66f203abe213e03a92ceb8bce7f46c`;
cadeia: acompanhamento antes do núcleo):

- `gerador/verificar_acesso.py`: verificador fail-closed do teste
  negativo da condição 3 do ADR 0001 — GET sem cookies, sem seguir
  redirecionamentos e sem credencial sobre produção
  `<projeto>.pages.dev`, preview `*.<projeto>.pages.dev` e domínio
  próprio opcional. Só redirecionamento para o Access classifica
  `protegido`; HTTP 200 sem login classifica `exposto`; erro de
  rede, 401/403 sem identificação do Access, redirecionamento
  inesperado e página de login com 200 classificam `inconclusivo`
  e nunca aprovam. Entrada inválida e host reservado são recusados
  antes de qualquer requisição. Saída JSON sanitizada (superfície,
  host, status, classificação, motivo, instante), sem corpo nem
  eco da URL; códigos 0 aprovado, 1 exposto, 2 inconclusivo ou
  inválido.
- `tests/test_verificar_acesso.py`: 16 testes sintéticos com
  respostas injetadas, 16/16 local.
- `web/README.md`: comando exato pós-publicação e leitura dos
  códigos; evidência naquele repositório em
  `docs/evidencias/vtx-096-teste-negativo-preparacao-2026-12-17.md`.

Ensaio da CLI com host reservado recusado com código 2 sem rede.
Correção do revisor: falso positivo reproduzido de
redirecionamento absoluto para host qualquer com caminho
`/cdn-cgi/access/` classificando `protegido`; fechado fail-closed
(caminho Access só em redirecionamento relativo; absoluto só com
host `*.cloudflareaccess.com`), rótulo do preview validado e
domínio `*.cloudflareaccess.com` recusado como superfície; teste
novo e 16/16 local pelo revisor, além de ensaio real de `buscar`
contra servidor local 302 não seguido.
Ruff indisponível no ambiente do produtor e suíte completa do
acompanhamento não rodada localmente (declarado; CI integral verde
no PR #19).

## Declaração de reuso

Reaproveita as superfícies e a condição 3 do ADR 0001 (VTX-095), a
fronteira "sem login = bloqueio" e o build do `web/README.md`
(VTX-096), o padrão módulo em `gerador/` + teste de contrato +
evidência das preparações VTX-094/091/118 e a classificação
fail-closed com saída sanitizada do monitoramento da VTX-251.
Nenhuma dependência nova, nenhum código copiado de fora dos
repositórios.

## Limites nomeados (parcial)

- Samuel aprovar o cartão da escrita agrupada na Cloudflare
  (projeto Pages + Access Allow somente para o e-mail autorizado,
  produção e previews). Dono: Samuel.
- Depois de publicado, executar o verificador contra produção e
  um preview reais e registrar a saída como evidência do teste
  negativo; só então a VTX-096 fecha e dado real pode entrar
  atrás do Access.

Sem A2 novo, custo, publicação, segredo, dado real/pessoal ou
mudança administrativa. ROADMAP sem diff esperado (status e
contagem inalterados), regeneração só pelo gerador oficial.
Produtor não mescla nem revisa o próprio PR.
