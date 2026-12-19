# VTX-252 — triagem sanitizada dos 14 achados do `vtx-acompanhamento` (2026-12-18)

Estado: **parcial nomeada, não concluída**. Triagem autorizada por
Samuel em 2026-12-18 às 21:16 (America/Sao_Paulo), sem ler valores.
Nenhum valor, patch ou linha de achado foi lido, copiado ou
registrado: só metadados sanitizados do run `50412718309`
(regra/commit/contagem, evidência do PR #808) e, por commit,
data, mensagem e nomes de arquivos alterados, obtidos pela API.
Nenhuma rotação foi executada.

Decisão de Samuel em 2026-12-18 às 21:34 (America/Sao_Paulo): aceitar o descarte dos 14 achados como sintéticos de teste, sem rotação, com base na classificação por metadados sanitizados (commits de 2026-12-17 das VTX-118/091, só testes de recusa de credencial, mensagens nomeando credenciais sintéticas e 6 duplicados de merge), sem nenhum valor lido.

Escopo de repositórios de clientes segue decisão de Samuel (A2).

## Classificação achado a achado

Todos os 14 achados: **sintético de teste provável**. Nenhum
classificado como risco real; nenhum exige rotação pela evidência
de metadados. A prova é de contexto, não de valor: os commits são
de 2026-12-17, das tarefas de endurecimento que ensinam o
gerador e a aba a recusar credenciais (VTX-118 conexões,
VTX-091 atividade), mexem em arquivos de teste e dois deles
dizem literalmente "credenciais sintéticas" na mensagem.

| # | Regra | Commit | Data (UTC) | Arquivos do commit | Classificação e motivo |
| ---: | --- | --- | --- | --- | --- |
| 1–2 | `generic-api-key` ×2 | `826c2268eaf2` | 2026-12-17 16:18 | `tests/test_conexoes_gerador.py` | Sintético provável: mensagem "VTX-118: cobrir variantes Unicode e credenciais sintéticas"; só arquivo de teste. |
| 3–4 | `generic-api-key` ×2 | `eeef486605ef` | 2026-12-17 16:18 | `tests/conexoes.test.mjs` | Sintético provável: mensagem "VTX-118: cobrir variantes Unicode e credenciais sintéticas na aba"; só arquivo de teste, filho do commit anterior. |
| 5–8 | `generic-api-key` ×4 | `d7ae877e0412` | 2026-12-17 16:22 | merge do PR #25 (VTX-118): docs, evidência, `gerador/conexoes.py`, `web/conexoes-logica.js` e os dois testes acima | Sintético provável, duplicado de merge: os 4 são os mesmos dos commits 1–4 reaparecendo no patch textual do merge (`--log-opts` força patch de merge). |
| 9–10 | `private-key` ×2 | `d7ae877e0412` | 2026-12-17 16:22 | idem, merge do PR #25 | Sintético provável: formato de chave privada como fixture dos testes de recusa de credencial da VTX-118, no mesmo pacote dos sintéticos nomeados; nenhum arquivo de configuração ou segredo no commit. |
| 11–12 | `private-key` ×2 | `b28a481ed02d` | 2026-12-17 16:13 | merge do PR #23 (VTX-091): contrato, evidência, `gerador/atividade.py`, `tests/test_atividade.py` | Sintético provável: fixture dos testes fail-closed da fonte de atividade; commit de origem da branch é a revisão que "fecha variantes fail-closed", mexendo no mesmo teste. |
| 13–14 | `private-key` ×2 | `40707a352581` | 2026-12-17 16:18 | merge da `main` na branch `vtx097-catalogo`, mesmos 4 arquivos do PR #23 | Sintético provável, duplicado de merge: mesmo conteúdo dos achados 11–12 entrando de novo pelo merge. |

Contagem reconciliada: 14 registros sanitizados em 5 commits
únicos (a evidência anterior dizia 6 commits contando o commit
`d7ae877e0412` uma vez por regra). Descontados os duplicados de
merge (achados 5–8 e 13–14), são 8 achados subjacentes, todos em
contexto de teste de recusa de credencial.

## Limites da triagem

- Sem ler valores, não há prova de que cada literal é inventado;
  há evidência forte de contexto (mensagem nomeando sintético,
  só testes, tarefas de endurecimento, datas e duplicação por
  merge coerentes). Por isso "provável", não "descartado": o
  descarte com motivo registrado é de Samuel (A2).
- Se Samuel quiser certeza sem expor valor, o caminho é o dono
  conferir no cofre se alguma credencial real foi criada/usada
  em 2026-12-17 nesses projetos; pela operação conhecida, o
  acompanhamento só tinha dado sintético e nenhum segredo real
  foi provisionado nele (o token da VTX-305 nem foi criado).
- Recomendação: **não rotacionar nada** com base nestes achados;
  registrar o descarte como sintético de teste e, como correção
  de processo, montar literais sintéticos em tempo de execução
  nos testes do acompanhamento (mesma lição da VTX-206 no core),
  para o scanner parar de derrubar histórico alheio. Essa
  correção é tarefa do repositório alvo, fora deste pacote.

## Pendências nomeadas (parcial, não concluída)

- **Descarte dos 14 achados**: decidido por Samuel em 2026-12-18
  às 21:34, aceito como sintético de teste, sem rotação.
- **Escopo de repositórios de clientes (dono: Samuel)**: segue
  como estava; sem isso o aceite da VTX-252 não fecha.

Sem A2 executada além da triagem autorizada e do descarte decidido por Samuel, custo, publicação,
segredo, dado real ou pessoal ou mudança administrativa/de
visibilidade. ROADMAP sem mudança de status/contagem, só pelo
gerador (paridade no gate de CI). Produtor não mescla nem revisa
o próprio PR; branch congelada após abrir.

## Declaração de reuso

Reaproveitados: a evidência sanitizada do PR #808
([vtx-252-redisparo-pos-conserto-2026-12-18.md](vtx-252-redisparo-pos-conserto-2026-12-18.md),
regra/commit/contagem e formato), o plano
`docs/planos/2026-12-13-vtx-252.md` atualizado com a triagem e a
lição da VTX-206 sobre sintético montado em tempo de execução.
Lacuna procurada e não encontrada: nenhum metadado sanitizado
anterior por commit (data/mensagem/arquivos) dos achados — é o
que esta evidência passa a registrar, via comando novo
`commit-info` do helper da API, que nunca imprime patch nem
conteúdo. O conteúdo novo é só este registro e a reconciliação
de índice/plano/mestre/diário/frequência.
