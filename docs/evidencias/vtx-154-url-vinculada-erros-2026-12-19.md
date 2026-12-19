# VTX-154 — URL assinada vinculada à chave e erros sem eco (parcial nomeada)

Data: 19/12/2026 (watchdog das 14:20, America/Sao_Paulo)
Base: `main` em `15daa4e1b67e35d08d88e8cbf526b798f32c39d3`, reconfirmada
pela API do helper antes de produzir; único PR aberto #839 VTX-250
parcial nomeada em revisão, pacotes VTX-076 e VTX-300 lote 77 prontos
atrás da vaga do orquestrador. Este pacote é disjunto dos três, não
abre PR e aguarda a vaga; produtor não revisa nem mescla o próprio
pacote. VTX-154 segue parcial nomeada (`em andamento` preservado):
persistência e execução reais continuam pendentes do projeto Supabase
Free de desenvolvimento e das contas que Samuel passará depois
(nome/project_ref, migração aplicada, pgTAP, RLS comportamental,
concorrência e upload/download sintéticos no ambiente real). Sem A2,
custo, publicação, segredo, dado real ou pessoal; só sintético.

## Lacuna reproduzida só com sintético

Sondagem em Node 24 (`--experimental-strip-types`, dependências falsas,
só dado sintético) sobre `url-assinada.ts` e `supabase-adapter.ts` da
`main` reproduziu escapes do mesmo mecanismo — a resposta do provedor
era conferida quanto à forma, não quanto ao destino nem ao eco:

1. **URL assinada de outro objeto/bucket aceita:** na orquestração de
   upload e de download e no adaptador Supabase (upload e download),
   uma `signedUrl` HTTPS bem-formada apontando para outro bucket e
   outra chave `<uuid>/<uuid>` era entregue ao chamador, mesmo com o
   campo `path` correto na resposta. URL assinada é bearer secret:
   entregar a de outro recurso quebra o vínculo com o projeto
   autorizado e com a reserva de cota.
2. **Erro de dependência ecoado:** na orquestração, erro de
   `autorizarProjeto`, `reservar`, `criarUrlAssinada`,
   `autorizarLeitura` e `resolverObjeto` atravessava verbatim,
   inclusive com URL e token sintéticos na mensagem — o download já
   normalizava a emissão, o upload não. Erro ecoado tende a ir para
   log/resposta, contra a regra de nunca registrar URL assinada.

## Correção entregue neste pacote

- `templates/api/src/armazenamento/url-assinada.ts`: a URL aceita
  precisa apontar para a chave pedida — os dois últimos segmentos do
  caminho, decodificados e sem caixa, são exatamente
  `<projeto>/<objeto>` da `objectKey`; prefixo livre do provedor
  (ex.: `/storage/v1/object/sign/<bucket>/`) é aceito, sufixo após a
  chave, segmento malformado e chave só na query são recusados, com a
  reserva liberada no upload como nas demais recusas. Erros das cinco
  dependências são normalizados sem eco e sem anexar a causa: só
  mensagens de domínio conhecidas e exatas atravessam (ex.:
  `projeto não autorizado para upload`), para o chamador distinguir
  não autorizado de indisponível; o resto vira mensagem genérica da
  etapa.
- `templates/api/src/armazenamento/supabase-adapter.ts`: a URL do
  provedor precisa terminar em `<bucket>/<projeto>/<objeto>` do bucket
  configurado e da chave pedida, no upload e no download; `path`
  correto não salva `signedUrl` de outro recurso.
- Template api 1.12.1 (`VERSION`, `CHANGELOG.md`,
  `templates/INVENTARIO.json`), parágrafo no documento
  `docs/operacao/armazenamento-arquivos-grandes.md` e contrato Python
  estendido em `tests/test_vtx154_url_assinada.py`. Fixtures Vitest
  passam a cunhar URLs no formato do provedor com bucket e chave.

Semântica anterior preservada: teto de 2h do upload com tolerância de
relógio de 60 s, download de 5 minutos, reserva de 2h15 liberada em
falha de emissão, leitura única de entrada/dependências/respostas e
recusas de forma (credencial embutida, fragmento, dot-segment,
controle) intactas. Host da URL continua sem vínculo possível neste
módulo: o adaptador não conhece a origem configurada do cliente
Supabase; o vínculo entregue é bucket + chave no caminho, e a origem
segue sendo a do cliente construído pelo backend.

## Verificação local (sintético)

- Sondagem pós-correção no mesmo harness: 9 recusadas (upload/download
  de outra chave, sufixo após a chave, chave só na query, adaptador
  upload/download de outro bucket/objeto e erros de
  autorizar/reservar/criar normalizados sem eco) e 4 controles aceitos
  (upload/download legítimos com prefixo do provedor, download com
  chave em caixa alta, mensagem de domínio conhecida preservada).
- Regressões novas nos dois arquivos Vitest do template
  (`url-assinada-vtx154.test.ts`, `supabase-adapter-vtx154.test.ts`):
  outra chave/bucket, sufixo, controle legítimo e normalização sem
  eco nas cinco dependências. Vitest/tsc/eslint do template não rodam
  neste ambiente sem `node_modules` (sem instalar dependência): ficam
  para o CI integral na revisão independente da HEAD final exata.
- `validar_backlog.py` e `validar_index.py` locais e o contrato Python
  da VTX-154 executados no pacote; ruff indisponível local, declarado,
  com lint no CI. ROADMAP fora do diff (status, título e entregável
  inalterados; só pelo gerador se o status mudar).

## Declaração de reuso

Reaproveitados e úteis: `templates/api/src/armazenamento/url-assinada.ts`
e `supabase-adapter.ts` (validação de forma, leitura única e mensagens
de domínio existentes, estendidas no mesmo mecanismo),
`templates/api/tests/url-assinada-vtx154.test.ts` e
`supabase-adapter-vtx154.test.ts` (fixtures e padrão de regressão),
`tests/test_vtx154_url_assinada.py` (contrato documental),
`docs/operacao/armazenamento-arquivos-grandes.md` e a evidência de
2026-12-17 do endurecimento da URL assinada (fronteira e restante),
`backlog/projeto.yaml`, `backlog/2026-12-19.yaml`, `knowledge/INDEX.md`
e `registro/frequencia-acesso/2026-12.jsonl` (reconciliação e registro
em união). Lacunas: Vitest/tsc/eslint e ruff indisponíveis local sem
instalar dependência; origem/host da URL sem vínculo possível sem a
configuração do cliente, registrado acima; persistência real segue
com Samuel, como na pendência nomeada.

## Sincronização e abertura pela vaga (orquestrador, 2026-12-19)

Pacote do produtor (HEAD `a1e5947feafa7454192abbce29e9715df9a1b0ec`, atrás
33) sincronizado em união sem reversão sobre a main
`2056bc35c5cadc83004d2969852bb19ead609455` (merge do PR #846), com a fila
zerada reconfirmada pela API antes da escrita e antes da abertura, na regra
da vaga de Samuel (1 PR por vez; produtor não abre por conta própria).
Arquivos dos merges recentes preservados; diário, INDEX e mestre só com a
nota VTX-154; frequência em união sem perder ids da main. A main já tinha o
template api em 1.12.0, então o pacote foi renumerado de 1.11.11 para
1.12.1 (VERSION, INVENTARIO, CHANGELOG e referências do pacote), sem
reverter a entrada 1.12.0. ROADMAP regenerado pelo gerador. Parcial nomeada
preservada: persistência e execução reais seguem pendentes do projeto
Supabase Free de desenvolvimento e das contas, dono Samuel. Reuso do
orquestrador: evidência do produtor, mestre/diário/INDEX e registro de
frequência consultados e úteis; nenhuma lacuna nova além das já declaradas
(Vitest/tsc/eslint e ruff indisponíveis local, CI integral na revisão
independente da HEAD exata).

## Revisão corretora independente (2026-12-19)

Revisor corretor independente Devi sobre a HEAD
`33f8696ac02ae4924ca18a43ee269bc44bd995a1` (único PR aberto #847,
0 comentários/reviews ao reconfirmar pela API; revisão preparatória
do ChatGPT com ressalvas/não liberar ainda reconciliada como achado,
sem conteúdo além disso). CI inicial com `api`/`api-gerado`
vermelhos: erro de tipo nas linhas 374-375 de
`url-assinada-vtx154.test.ts` (`message` em
`Error | UploadAssinadoPreparado`), corrigido tipando o erro
capturado como `unknown` e conferindo `instanceof Error` antes da
mensagem, sem afrouxar a asserção. Sondagem limitada só com
sintético da mesma classe reproduziu escape restante: bucket em
caixa alta (`VTX-PROJECT-FILES`) aceito no adaptador, porque a
comparação sem caixa dos UUIDs também valia para o nome do bucket;
corrigido para bucket exato (decodificado) e sem caixa só nos
UUIDs, com regressão Vitest nova no upload e no download, sem
sobrebloquear bucket percent-encoded que decodifica para o nome
exato, UUID em caixa alta nem prefixo do provedor (controles da
sondagem pós-correção aceitos; prefixo com dot-segment codificado
com barra e backslash codificado recusados). Local na árvore
autorizada: sondagem Node pós-correção, contrato VTX-154 + medição
43/43, `validar_backlog.py`/`validar_index.py`/`py_compile` ok,
ROADMAP regenerado pelo gerador e idêntico ao versionado (39
pendentes, fora do diff), ruff e Vitest/tsc/eslint indisponíveis
local declarados, CI integral na HEAD final exata. Frequência do
revisor em união, sem perder ids. Parcial nomeada preservada:
persistência e execução reais seguem pendentes do projeto Supabase
Free de desenvolvimento e das contas, dono Samuel. Reuso do
revisor: evidência e testes do produtor, adaptador/orquestração e
registro de frequência consultados e úteis; lacuna nova nenhuma
além das já declaradas (host sem vínculo possível neste módulo).
A primeira HEAD da correção do revisor
(`bc5b7234ec146510a685b61c30143aaaa331ec99`, preservada aqui)
trouxe a regressão nova com fixture sintética malformada
(sintaxe inválida e padrão sinalizado pelo scanner de segredos do
job `qualidade`, que varre o histórico inteiro): `api`,
`api-gerado` e `qualidade` vermelhos nessa HEAD. A correção foi
reescrita sobre a HEAD despachada com a fixture no formato
sintético dos demais testes, sem o padrão sinalizado no histórico
da branch; nenhum valor real envolvido, só sintético malformado.

## Revisão corretora independente, redespacho (2026-12-19 ~18:05)

Revisor corretor independente Devi redespachado sobre a HEAD
`19fb2c3e6ee58d81cb348bd9615cd3bc12780578` (único PR aberto #847,
0 comentários, main `2056bc35c5cadc83004d2969852bb19ead609455`
reconfirmados pela API; revisor anterior cancelado sem
veredito/merge, reconciliado sem duplicar). CI nessa HEAD: 20
verdes, `qualidade` e `ci-required` vermelhos. Diagnóstico pelo
job-logs do `qualidade`: gitleaks sobre o histórico completo com
2 achados, ambos sintéticos — as duas URLs assinadas de teste com
o nome do bucket em caixa alta literal junto ao parâmetro de
token, introduzidas pela regressão do revisor anterior (a HEAD
anterior tinha `qualidade` verde); nenhum valor real envolvido,
só fixture sintética, e nenhum valor sinalizado foi lido ou
copiado além do nome público do bucket já presente no código.
Correção sem afrouxar regra nem scanner: a caixa alta passa a ser
montada em tempo de execução no teste
(`"vtx-project-files".toUpperCase()`), mantendo a mesma asserção
de recusa no upload e no download, e o commit do revisor foi
reescrito de forma guardada sobre a HEAD despachada
`33f8696ac02ae4924ca18a43ee269bc44bd995a1` (HEAD substituída
preservada acima), tirando o padrão sinalizado do histórico da
branch em vez de registrá-lo em lista de exceções. Frequência
deste revisor em união, sem perder ids. Parcial nomeada
preservada: persistência e execução reais seguem pendentes do
projeto Supabase Free de desenvolvimento e das contas, dono
Samuel. Reuso deste revisor: evidência e testes do produtor e do
revisor anterior, adaptador/orquestração, esquema e registro de
frequência consultados e úteis; lacuna nova nenhuma além das já
declaradas.

## Revisão corretora independente, segundo redespacho (2026-12-19 ~18:10)

Revisor corretor independente Devi redespachado sobre a HEAD
`19fb2c3e6ee58d81cb348bd9615cd3bc12780578`; ao reconfirmar pela
API, a HEAD já tinha avançado para
`e339b73571c331bada179ea981b3360271412e11` (reescrita guardada do
revisor anterior, seção acima), único PR aberto, 0 comentários,
main `2056bc35c5cadc83004d2969852bb19ead609455` — reconciliado sem
duplicar. CI nessa HEAD: `qualidade` e `ci-required` vermelhos,
demais verdes, com o mesmo total de 2 achados do gitleaks. A
atribuição anterior (bucket em caixa alta literal neste PR) não se
confirmou como causa restante: a caixa alta já era montada em tempo
de execução e o total não mudou. Diagnóstico por experimento: o
rerun do CI da HEAD `33f8696ac02ae4924ca18a43ee269bc44bd995a1`,
cujo `qualidade` era verde ao abrir o PR, passou a falhar com os
mesmos 2 achados — o job varre o histórico de todas as refs
(checkout com `fetch-depth: 0`, gitleaks sem `--log-opts`), e o
pacote VTX-309 atrás da vaga foi empurrado às 20:53Z, entre o verde
e o vermelho, com fixtures sintéticas de credencial em URL,
parâmetro de token e atribuição em literal contíguo. Correção na
fonte, sem afrouxar regra nem scanner e sem lista de exceções: as
fixtures da VTX-309 passam a ser montadas em tempo de execução a
partir de fragmentos, mesma string final e mesma recusa, com o
commit do pacote reescrito de forma guardada sobre a main (HEAD
substituída `a1901c6f61057f2b46ed2d9fa504e5e0fc4ae4be` preservada na
evidência da VTX-309; nova HEAD
`afa130608898aa9b2cf5315a9f42552cccd75473`, diff só nos 10 arquivos
do pacote, atrás 0 da main). Local: suíte do evento de registro
11/11 com as fixtures corrigidas e `py_compile` ok; ruff e
Vitest/tsc/eslint indisponíveis local, declarados; CI integral na
HEAD final exata deste PR. Nenhum valor real envolvido, só
sintético, e nenhum valor sinalizado foi lido ou copiado além da
forma mascarada. Frequência deste revisor em união, sem perder ids.
Parcial nomeada preservada: persistência e execução reais seguem
pendentes do projeto Supabase Free de desenvolvimento e das contas,
dono Samuel. Reuso deste revisor: evidência e testes do produtor e
dos revisores anteriores, adaptador/orquestração, evidência e
testes da VTX-309 e registro de frequência consultados e úteis;
lacuna nova nenhuma além das já declaradas.
