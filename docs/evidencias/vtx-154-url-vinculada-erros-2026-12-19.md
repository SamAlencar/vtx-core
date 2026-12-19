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
