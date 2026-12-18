# Auditoria de exposição pública e classificação de informações internas — VTX-302

- **Data:** 2026-12-14
- **Repositório/HEAD-base:** `SamAlencar/vtx-core` · `96b95bc1fceb3896eaee9e4a3beb0164147b9dcf` (`main`)
- **Escopo:** superfícies públicas da VTX identificadas a partir do repositório e de suas referências explícitas.
- **Método:** leitura da metadata GitHub e árvore recursiva (829 arquivos versionados); inspeção do README, regras de visibilidade, backlog/schema/diário, governança A2, mapa de contas, segurança, workflow, relatório Gitleaks, documentação e amostras representativas de projetos e templates.
- **Natureza:** auditoria documental e somente leitura; não é pentest, certificação LGPD nem auditoria das contas externas.

## 1. Resultado executivo

**Achado principal — risco alto:** o repositório `vtx-core` está publicamente visível (`private=false`, `visibility=public`), embora sua descrição na API ainda o chame de “núcleo privado”. O README informa que a exposição é temporária e instrui a não inserir segredos, dados pessoais ou conteúdo interno sensível. Apesar dessa advertência, a árvore pública contém material classificado como **interno**: backlog detalhado e diários, decisões e regras operacionais, mapa documental de contas/serviços, arquitetura, instruções de agentes e documentação de produto/pilotos com planejamento, escopo e decisões técnicas.

O achado é exposição de informação interna, não evidência de credencial ou dado real de cliente. A varredura Gitleaks no histórico completo do commit-base foi concluída com sucesso no job `qualidade` do run [49333598182](https://github.com/SamAlencar/vtx-core/actions/runs/49333598182), sem detecção reportada. O relatório Gitleaks anterior documenta a limitação da ferramenta: ela não cobre sistemas externos nem arquivos não versionados.

**Aceite VTX-302:** as superfícies identificadas estão inventariadas abaixo, com fonte, classificação, risco e encaminhamento. Como há informação interna exposta, o relatório registra a ocorrência e o plano de correção; nenhuma ação sujeita a A2 foi executada.

## 2. Inventário das superfícies públicas

| Superfície | Evidência verificável | Informação/classificação | Risco | Encaminhamento |
|---|---|---|---|---|
| Repositório GitHub `SamAlencar/vtx-core` | [Repositório](https://github.com/SamAlencar/vtx-core); API de metadata; árvore `main` em `96b95bc1fceb3896eaee9e4a3beb0164147b9dcf` | **Interno exposto:** 829 arquivos versionados abrangem backlog e notas, decisões, processos, mapa de acessos, documentação técnica, agentes, projetos-piloto, templates e testes. **Público** somente o subconjunto explicitamente destinado à divulgação. **Confidencial** (segredos, PII, dados/código de clientes) não deve existir aqui. | **Alto** | Samuel decide se a visibilidade pública temporária continua. Se houver autorização para manter publicação, separar uma allowlist pública e mover/sanitizar conteúdo interno em fluxo próprio. |
| Histórico Git, branches e metadados de colaboração | Coleções de commits, branches, issues e PRs do repositório; API expõe essas coleções. O repositório informa 6 itens abertos e a consulta de releases retornou zero. | **Interno:** nomes de branches, títulos, comentários, diffs, autoria, decisões, cronologia e referências de trabalho podem revelar operação e planejamento. | **Alto** | Considerar histórico e discussões como públicos, não apenas o estado atual de `main`. Uma eventual limpeza histórica/rewrite exige plano separado e aprovação A2; remover um arquivo do HEAD não apaga commits antigos. |
| GitHub Actions: workflows, execuções e logs | [Workflow de testes](https://github.com/SamAlencar/vtx-core/blob/main/.github/workflows/testes.yml); run [49333598182](https://github.com/SamAlencar/vtx-core/actions/runs/49333598182). Job `qualidade` e etapa Gitleaks concluídos com sucesso; na coleta, outros jobs ainda estavam em execução. Nenhum artefato foi listado para esse run. | **Interno:** nomes de jobs, execução, logs e eventuais artefatos podem revelar stack, estrutura, falhas e detalhes operacionais. **Confidencial:** tokens/valores de segredo nunca devem aparecer em logs ou artefatos. | **Médio** | Manter logs sem valores secretos; revisar qualquer novo upload de artefato antes de habilitá-lo. A evidência de Gitleaks é pontual ao commit/histórico varrido. |
| Painel central e site GitHub Pages | [Repositório painel-central](https://github.com/SamAlencar/painel-central) está público; [painel](https://samalencar.github.io/painel-central/). README do core e `backlog/SCHEMA.md` documentam exportação de `id`, `titulo`, `fase`, `area`, `prioridade` e `status`. | **Público por contrato:** campos de acompanhamento acima. Títulos/áreas/prioridades continuam sujeitos a triagem para não revelar assunto interno. Notas, responsáveis, caminhos e detalhes não pertencem ao payload público documentado. | **Médio** | Preservar a lista permitida; revisar títulos/áreas antes de inserir dados novos no backlog e conferir o payload real do painel em auditoria própria, sem ampliar campos. |
| Documentação e base de conhecimento no core | `knowledge/`, `docs/`, `agents/`, `.cursor/`, `.github/` e `backlog/`; exemplos: `knowledge/operacao/contas-e-acessos.md`, `knowledge/processos/governanca-e-aprovacoes.md`, `backlog/decisoes.yaml` e `backlog/2026-12-14.yaml`. | **Interno:** papéis, instruções de agentes, regras de aprovação, decisões, estado de tarefas, notas, ferramentas, serviços usados e organização operacional. O mapa de acessos não contém senhas, mas revela donos, finalidades e onde os acessos são geridos. | **Alto** | Não tratar o aviso no README como controle de acesso. Samuel deve decidir a destinação; depois, separar material público e interno e revisar também os diários/histórico. |
| Documentação dos pilotos e projetos | `projects/README.md`, `projects/med-hub/`, `projects/plataforma-projetos/` e `projects/site-vtx/README.md`. Amostras: PRD/plano do med-hub, ADRs e lacunas técnicas dos pilotos. | **Interno:** planejamento de produto, escopo, roadmap, decisões técnicas, limites de esforço, estratégia, hipóteses comerciais e referências a repositórios externos. O plano do med-hub declara uso de dados sintéticos; não foi identificado dado real de paciente na amostra examinada. | **Alto** | Manter documentação de cliente/produto fora do core público; migrar/sanitizar somente em tarefa autorizada. Não acessar nem alterar repositórios externos nesta auditoria. |
| Repositórios externos referenciados | Links em `projects/README.md`, `projects/med-hub/README.md` e `projects/site-vtx/README.md` citam `4medco-base-conhecimento`, `4medco-med-hub`, `vtx-systems-site`, `4medco-website` e `plataforma-projetos`. | **Interno por documentação**; a visibilidade e as permissões atuais desses repositórios não foram confirmadas nesta rodada. A existência de um link público não prova que o destino seja público. | **Médio** | Confirmar classificação/visibilidade em inventário autorizado separado antes de qualquer compartilhamento. Nenhuma tentativa de acesso a conteúdo privado foi feita. |
| Releases e artefatos | API de releases retornou zero; API de artefatos do run `49333598182` retornou lista vazia. | Nenhuma release/artefato atual foi identificado nessas consultas. Isso não elimina a superfície potencial de futuras publicações ou execuções antigas. | **Baixo** | Repetir a conferência quando houver release, upload de artefato ou mudança no workflow. |

## 3. Classificação consolidada

- **Público:** README e metadados destinados à apresentação; campos estritamente permitidos do painel; conteúdo cuja divulgação tenha sido explicitamente aprovada.
- **Interno:** backlog completo e diários, decisões A2, notas e responsáveis, mapa de contas/acessos, regras e prompts de agentes, arquitetura, documentação de produto/pilotos, planos, estimativas e detalhes de operação. Há ocorrências desta classe no repositório público atual.
- **Confidencial:** credenciais/tokens, chaves, dados pessoais identificáveis, dados de saúde reais, dados/código de clientes e documentos privados. Não foi identificada ocorrência na amostra documental; Gitleaks não reportou segredo no histórico do commit-base. Isso não certifica contas externas, conteúdo não versionado, anexos de terceiros ou dados fora do repositório.

## 4. Achados e plano recomendado

1. **ALTO — repositório público contém informação interna.** Evidência: superfícies e arquivos listados na tabela. Encaminhamento: decisão explícita de Samuel sobre a continuidade da visibilidade pública; depois, se autorizado, separar conteúdo público/internal, mover ou sanitizar documentos e reduzir o conteúdo publicado a uma lista permitida.
2. **ALTO — histórico e colaboração também são públicos.** Evidência: coleções GitHub de commits, branches, issues e PRs. Encaminhamento: qualquer saneamento deve considerar histórico, discussões e logs; eventual reescrita de histórico é irreversível e exige A2 individual.
3. **MÉDIO — painel público depende da higiene dos campos.** Evidência: contrato documentado de exportação do backlog. Encaminhamento: manter campos permitidos e revisar títulos/áreas/prioridades antes de registrá-los.
4. **MÉDIO — repositórios externos são citados, mas não revalidados.** Encaminhamento: confirmar visibilidade e permissões por inventário autorizado, sem inferir que links ou nomes indicam acesso público.
5. **MÉDIO — licença do código não está declarada na metadata do repositório.** Encaminhamento: Samuel/assessoria define se e sob qual licença o código pode ser reutilizado; disponibilidade pública não deve ser tratada como concessão de licença.

## 5. Limites e decisões preservadas

- Inspecionada a árvore versionada e as superfícies explicitamente referenciadas pelo repositório; conteúdo externo, contas, permissões efetivas, domínios não listados e repositórios privados não foram auditados.
- A varredura Gitleaks do histórico completo no run citado passou sem detecção. Não equivale a prova de ausência absoluta de segredo, PII ou informação confidencial.
- Nenhuma visibilidade, permissão, publicação, domínio, integração, conta, credencial ou configuração administrativa foi alterada.
- Nenhum conteúdo foi removido ou reescrito no histórico.
- **A2 permanece com Samuel** para mudança de visibilidade, permissões, publicação/compartilhamento externo ou saneamento que altere o conteúdo publicado. Este relatório não concede autorização nem presume decisão.
- O painel central e os repositórios externos não foram modificados.

## 6. Fontes primárias consultadas

- [README do vtx-core](https://github.com/SamAlencar/vtx-core/blob/main/README.md)
- [Schema do backlog](https://github.com/SamAlencar/vtx-core/blob/main/backlog/SCHEMA.md)
- [Governança e aprovações](https://github.com/SamAlencar/vtx-core/blob/main/knowledge/processos/governanca-e-aprovacoes.md)
- [Mapa de contas e acessos](https://github.com/SamAlencar/vtx-core/blob/main/knowledge/operacao/contas-e-acessos.md)
- [Isolamento por cliente](https://github.com/SamAlencar/vtx-core/blob/main/knowledge/seguranca/isolamento-clientes.md)
- [Relatório Gitleaks anterior](https://github.com/SamAlencar/vtx-core/blob/main/knowledge/seguranca/relatorio-gitleaks-vtx-core-2026-12-13.md)
- [Workflow de testes](https://github.com/SamAlencar/vtx-core/blob/main/.github/workflows/testes.yml)
- [Painel central](https://samalencar.github.io/painel-central/)

## 7. Atualização estrutural da árvore — 14/12/2026

A contagem de 829 arquivos na seção 2 é a fotografia da auditoria original, baseada na HEAD `96b95bc1fceb3896eaee9e4a3beb0164147b9dcf`; não é a contagem atual. Na `main` posterior `0d5d987f5513c33dcaebf0d40209b03121bfa114`, a árvore recursiva consultada pela API contém **881 arquivos versionados**. Foram confirmadas as contagens: `templates/` 299, `docs/` 139, `knowledge/` 116 e `tests/` 99. A distribuição completa, a distinção entre operação e desenvolvimento do próprio repositório e a política de carga constam no [Mapa de classificação do repositório](mapa-classificacao-repositorio.md).

Esta atualização é estrutural e documental. Ela não revalida por si só visibilidade, permissões, logs, artefatos, histórico ou repositórios externos descritos nas seções anteriores. O achado de informação interna no repositório público continua sem saneamento: visibilidade, permissões, publicação e conteúdo público permanecem decisões separadas, não executadas nesta entrega.

## 8. Complemento de inventário e revalidação — 15/12/2026

**Base desta rodada:** `main` em `b303cb5ffeb3c6080808c9289d354c8777c118af`. Esta seção amplia a auditoria anterior para as demais superfícies diretamente referenciadas no README do núcleo; não substitui nem reescreve os achados históricos acima.

### 8.1 Superfícies adicionais verificadas

| Superfície | Evidência da API/arquivo | Classificação | Risco e encaminhamento |
|---|---|---|---|
| `SamAlencar/vtx-acompanhamento` | [Metadados do repositório](https://github.com/SamAlencar/vtx-acompanhamento) retornam `visibility=public`. O [README](https://github.com/SamAlencar/vtx-acompanhamento/blob/main/README.md) o descreve como “projeto interno, privado”. | **Interno exposto:** [PRD MVP](https://github.com/SamAlencar/vtx-acompanhamento/blob/main/docs/prd-mvp.md) e [schema experimental](https://github.com/SamAlencar/vtx-acompanhamento/blob/main/registro/SCHEMA.md) descrevem objetivos, arquitetura, critérios e planejamento internos. [Fixture](https://github.com/SamAlencar/vtx-acompanhamento/blob/main/data/preview.synthetic.json) declara-se sintética/fictícia. | **Alto:** divergência objetiva entre o rótulo “privado” e a visibilidade pública observada. Confirmar a intenção com o responsável; qualquer mudança de visibilidade ou permissão requer A2. Nenhuma alteração foi feita no repositório F11. |
| `SamAlencar/painel-central` e GitHub Pages | [Metadados](https://github.com/SamAlencar/painel-central), [README](https://github.com/SamAlencar/painel-central/blob/main/README.md), [workflow Pages](https://github.com/SamAlencar/painel-central/blob/main/.github/workflows/pages.yml), [módulo VTX](https://github.com/SamAlencar/painel-central/blob/main/modulos/vtx.json). | **Público por desenho:** repositório e site. **Interno exposto:** o JSON VTX inclui resumo operacional, progresso, frentes, datas, atividades, destaques, notas e avisos, além dos campos mínimos de tarefa descritos no README do núcleo. | **Alto:** a exportação observada não corresponde à whitelist resumida no README do vtx-core. O filtro [sanitizar.py](https://github.com/SamAlencar/painel-central/blob/main/scripts/sanitizar.py) detecta padrões de segredos/PII/valores, mas não substitui uma allowlist semântica de campos e conteúdo interno. Rever contrato e sanitização antes de qualquer nova publicação; nenhuma alteração foi feita no painel. |
| Workflows, execuções, logs e artefatos dos três repositórios | [Workflow de atualização](https://github.com/SamAlencar/painel-central/blob/main/.github/workflows/atualizar.yml), [workflow Pages](https://github.com/SamAlencar/painel-central/blob/main/.github/workflows/pages.yml), workflows dos repositórios públicos. | **Público por padrão:** definições e metadados de Actions; logs e artefatos devem ser tratados como públicos até inspeção. | **Médio/alto:** revisão de conteúdo de logs/artefatos não foi exaustiva. Não baixar, editar ou excluir artefatos nesta tarefa. |

### 8.2 Evidência de CI e limites de varredura

- `vtx-core`, commit `b303cb5ffeb3c6080808c9289d354c8777c118af`: workflow de push #1912, run `49449755998`, **18/18 jobs concluídos com sucesso**, incluindo `unittest`, `qualidade` e `ci-required`. O job `qualidade` executou Gitleaks no histórico completo deste repositório.
- `vtx-acompanhamento`, commit `a3af12f8e8501236ad51c358f3d3b1eab4d00e5d`: workflow #22, run `49444462375`, job de testes concluído com sucesso; os jobs consultados não mostram Gitleaks.
- `painel-central`, commit `faa94d5762250b5adf9d546a63ec33ba22ea1b42`: não foi localizado run de evento `push` ou `schedule` associado a esse SHA na consulta realizada. Isso não prova ausência de outras execuções.

A evidência de Gitleaks cobre somente o histórico do `vtx-core` no run citado. Não há base para afirmar ausência global de segredos ou PII nos históricos dos outros repositórios, em logs/artefatos ou em toda a página publicada. Os arquivos amostrados não foram tratados como prova de cobertura integral.

### 8.3 Achados complementares e encaminhamentos

1. **B-01 — alto: visibilidade incompatível com a classificação documental do acompanhamento.** O repositório está público na API, embora o README o descreva como privado, e contém PRD e contratos experimentais internos. Encaminhamento: confirmar a intenção e solicitar decisão A2 antes de qualquer mudança de visibilidade, permissão ou publicação.
2. **B-02 — alto: payload público do painel excede o contrato resumido.** O módulo VTX publicado contém campos operacionais e notas que não aparecem na whitelist descrita pelo README do núcleo. Encaminhamento: revisar allowlist e filtro semântico; publicação/alteração do painel permanece fora deste PR.
3. **B-03 — médio/alto: cobertura de segredo e revisão de logs não é equivalente entre os três repositórios.** Há Gitleaks comprovado apenas no run do vtx-core desta rodada. Encaminhamento: definir cobertura verificável por repositório e política de sanitização de logs/artefatos.

### 8.4 Estado da VTX-302

O complemento confirma novas superfícies e ocorrências de informação interna exposta, com evidência, classificação, risco e encaminhamento. A VTX-302 permanece **em andamento/parcial** até que a cobertura de segredo/PII dos históricos, logs e artefatos restantes seja demonstrada e os itens fora do escopo de inspeção sejam inventariados. Qualquer correção de visibilidade, permissão, conteúdo publicado ou workflow que altere publicação depende de decisão A2 aplicável. Este complemento não altera repositórios externos, F11, painel, permissões, visibilidade, publicação ou ROADMAP.

## 9. Revalidação de workflows, branches e artefatos — 16/12/2026

A revalidação somente-leitura e sua matriz completa estão em [evidência VTX-302 de 16/12](../evidencias/vtx-302-revalidacao-superficies-2026-12-16.md). Foram observados três repositórios públicos, pelo menos 300 refs no vtx-core, ausência de Gitleaks nos workflows consultados do painel-central e vtx-acompanhamento, 375 artefatos SBOM no vtx-core e um artefato Pages no painel. Os nomes dos campos publicados pelo painel e a ausência de allowlist semântica foram rechecados sem reproduzir valores operacionais.

Novos achados: B-04 (alto, cobertura de secret scanning não demonstrada nos outros dois repositórios), B-05 (médio, inventário de artefatos sem inspeção de conteúdo e metadado de expiração inconsistente no Pages) e B-06 (médio, pelo menos 300 refs públicas no vtx-core revelam metadados de trabalho). Não foram lidos logs brutos nem conteúdos de artefatos, e não se declara ausência absoluta de segredos/PII. Nenhum repositório externo, workflow, artefato, permissão, visibilidade ou publicação foi alterado. A VTX-302 permanece parcial; ROADMAP não muda enquanto o status efetivo continuar pendente.

## 10. Cobertura de logs, artefatos e secret scanning — 16/12/2026

A rodada completa, com matriz por repositório, está em
[evidência VTX-302 de cobertura](../evidencias/vtx-302-cobertura-logs-artefatos-2026-12-16.md).
O inventário passa a cobrir também `SamAlencar/plataforma-projetos`
(público, `master` sem proteção, 8 arquivos de idealização, 0 artefatos,
0 releases): **interno exposto**. Nos quatro repositórios não há releases;
só o `vtx-core` tem branch padrão protegida e só o `painel-central` tem
Pages e secret scanning do GitHub habilitado (0 alertas abertos).

Secret scanning e push protection estão **desabilitados** em `vtx-core`,
`vtx-acompanhamento` e `plataforma-projetos` (API 404); code scanning não
tem análise e Dependabot alerts estão desabilitados nos quatro. O
`vtx-core` compensa parcialmente com Gitleaks no CI; `vtx-acompanhamento`
não tem Gitleaks no workflow e, na `plataforma-projetos`, o workflow
`gitleaks` consta registrado mas o arquivo não existe na `master`, a única
execução localizada falhou e o log expirou.

Conteúdo inspecionado por amostragem nomeada, só com contagens de padrões
e sem reproduzir valores: SBOM mais recente do `vtx-core` (1.102
componentes; 0 token/chave/CPF; e-mails de mantenedores de pacotes) e
artefato Pages do painel (0 em todas as categorias); logs de 4 jobs nos
quatro repositórios (0 token/chave privada/CPF; atribuições de
secret/token mascaradas). Amostra de 2 de 546 artefatos e 4 de 3.941 runs:
ausência absoluta não é afirmada.

Novos achados: B-07 (alto, secret scanning desabilitado em 3 de 4
repositórios — habilitar é A2 de Samuel), B-08 (médio, gitleaks da
plataforma fora da branch padrão — dono `agente-qualidade-seguranca`, em
tarefa própria) e B-09 (médio, branches padrão sem proteção fora do
`vtx-core` — A2). Nenhuma visibilidade, permissão, publicação, workflow ou
artefato foi alterado. A VTX-302 permanece parcial nomeada até a decisão
A2 sobre secret scanning/proteção e cobertura automatizada contínua;
ROADMAP não muda enquanto o status efetivo continuar pendente.

## 11. Cobertura contínua somente-leitura (2026-12-16)

A cobertura automatizada contínua pedida na seção 10 foi entregue em
seguida, sobre a `main` `463c0474`, e a rodada completa está em
[evidência VTX-302 de cobertura contínua](../evidencias/vtx-302-cobertura-continua-2026-12-16.md):
`scripts/auditar_superficies_publicas.py` inventaria os quatro
repositórios e amostra artefatos/logs só por contagens de padrões, sem
imprimir valor de segredo, e
`.github/workflows/vtx-302-auditar-superficies.yml` agenda a auditoria
diária (06:23 UTC) com permissões apenas de leitura e sem segredo
configurado. Testes em `tests/test_auditar_superficies_publicas.py`.
Amostra acumulada: 4 de 618 artefatos e 8 logs de 4.095 runs, sem
token/chave/CPF/bearer; ausência absoluta não é afirmada.

Limites nomeados: o primeiro run agendado ainda não ocorreu (workflow
sem runs até 2026-12-16), e o token do job alcança o `vtx-core`; nos
outros repositórios, endpoints que exigem permissão neles aparecem como
lacunas nomeadas no relatório do run. A VTX-302 permanece parcial
nomeada somente até decisão A2 de Samuel sobre: habilitar secret
scanning/push protection e proteção de branch nos repositórios sem
cobertura (B-07/B-09) e, se quiser cobertura plena dos outros três pelo
agendamento, um token de leitura próprio. Nenhuma visibilidade,
permissão, publicação, workflow externo ou artefato foi alterado;
ROADMAP não muda enquanto o status efetivo continuar pendente.

## 12. Inventário completo do owner: nove repositórios (2026-12-16)

A rodada completa está em
[evidência VTX-302 do inventário do owner](../evidencias/vtx-302-inventario-owner-2026-12-16.md).
As rodadas anteriores inventariaram os repositórios referenciados pelo
`vtx-core`; o inventário do owner mostra **nove repositórios, todos
públicos**: além dos quatro conhecidos, `4medco-med-hub`,
`acestep-runpod`, `percept-drive`, `pub-policy` (Pages legacy) e
`tek-token` estavam fora da matriz. Secret scanning e push protection
estão habilitados, com 0 alertas abertos, em `painel-central`,
`acestep-runpod`, `pub-policy` e `tek-token`; desabilitados em
`vtx-core`, `vtx-acompanhamento`, `plataforma-projetos`,
`4medco-med-hub` e `percept-drive`. Só o `vtx-core` tem branch padrão
protegida. Totais: 699 artefatos, 4.270 runs, uma release pública sem
assets (`percept-drive` `v1.0.0`).

Amostra nova de conteúdo, só por contagens: dois artefatos
`.dockerbuild` do `acestep-runpod` (gzip, não ZIP — o auditor passou a
descomprimir gzip com teto e escanear) e o `github-pages` mais recente
do painel, sem token/chave/CPF/bearer; logs inteiros de jobs do
`4medco-med-hub`, `acestep-runpod` e `pub-policy`, sem padrão sensível
e com atribuições mascaradas. Amostra acumulada: 7 de 699 artefatos e
11 logs de 4.270 runs; ausência absoluta não é afirmada.

Classificação: `4medco-med-hub` é **interno exposto presumido**
(piloto referenciado, público, sem secret scanning nem proteção);
`acestep-runpod`, `percept-drive`, `pub-policy` e `tek-token` são
**públicos com intenção não registrada no `vtx-core`**. Novo achado
B-10 (médio): cinco repositórios públicos fora do inventário —
encaminhamento executado nesta rodada (inventário do owner e cobertura
contínua ampliada para os nove, com `workflow_dispatch` somente-leitura
para provar o run sem esperar o agendamento) e restante A2 de Samuel:
confirmar a intenção dos quatro não referenciados e decidir sobre
secret scanning/proteção (B-07/B-09 ampliados) e token de leitura para
cobertura plena dos outros oito pelo agendamento. Nenhuma visibilidade,
permissão, proteção, publicação ou artefato foi alterado; ROADMAP não
muda enquanto o status efetivo continuar pendente.

## 13. Secret scanning habilitado nos nove repositórios (2026-12-16)

Por decisão A2-2026-006 de Samuel em 2026-12-16 15:10 — habilitar
secret scanning onde for gratuito, sem custo novo — a rodada completa
está em
[evidência VTX-302 do secret scanning](../evidencias/vtx-302-secret-scanning-2026-12-16.md).
O inventário completo do owner tem nove repositórios, todos públicos:
`painel-central`, `acestep-runpod`, `pub-policy` e `tek-token` já
tinham secret scanning habilitado; `vtx-core`, `vtx-acompanhamento`,
`plataforma-projetos`, `4medco-med-hub` e `percept-drive` foram
habilitados pela API com verificação posterior. Resultado: **nove de
nove com secret scanning habilitado**, sem custo, sem mudança de
visibilidade ou billing e sem tocar repositório privado. O achado B-07
fica resolvido quanto ao secret scanning.

Push protection não foi alterada nesta decisão: segue habilitada nos
quatro anteriores e desabilitada nos cinco recém-habilitados. A
VTX-302 permanece parcial nomeada até decisão A2 sobre push
protection, proteção de branch (B-09), intenção dos repositórios não
referenciados, token de leitura para cobertura plena pelo agendamento
e o primeiro run comprovado da cobertura contínua. ROADMAP não muda
enquanto o status efetivo continuar pendente.

## 14. Push protection habilitada nos nove repositórios (2026-12-16)

Por decisão A2-2026-007 de Samuel em 2026-12-16 18:44 — habilitar
push protection onde for gratuito, sem custo novo — a rodada completa
está em
[evidência VTX-302 da push protection](../evidencias/vtx-302-push-protection-2026-12-16.md).
Os nove repositórios públicos do owner já tinham secret scanning
habilitado (A2-2026-006): `painel-central`, `acestep-runpod`,
`pub-policy` e `tek-token` já tinham push protection habilitada;
`vtx-core`, `vtx-acompanhamento`, `plataforma-projetos`,
`4medco-med-hub` e `percept-drive` foram habilitados pela API com
verificação posterior. Resultado: **nove de nove com secret scanning
e push protection habilitados**, sem custo, sem mudança de
visibilidade ou billing e sem tocar repositório privado.

A VTX-302 permanece parcial nomeada até decisão A2 sobre proteção de
branch (B-09), intenção dos repositórios não referenciados, token de
leitura para cobertura plena pelo agendamento e o primeiro run
comprovado da cobertura contínua. ROADMAP não muda enquanto o status
efetivo continuar pendente.

## 15. Primeiro run da cobertura contínua e revalidação (2026-12-17)

Rodada completa em
[evidência VTX-302 do primeiro run](../evidencias/vtx-302-primeiro-run-cobertura-2026-12-17.md).
O workflow `vtx-302-auditar-superficies.yml`, que tinha zero runs, foi
disparado manualmente na `main` `be431a0d` e concluiu com sucesso
(run `49964271472`, job `auditar` verde, achados `[]` nos nove
repositórios; amostra de 3 artefatos e 7 logs sem
token/chave/CPF/bearer e sem atribuição não mascarada; ausência
absoluta não é afirmada). O run também provou o limite do token do
job: endpoints de alertas retornaram 403 nos nove repositórios
(`abertos: null`), então o agendamento não enxerga alertas abertos —
cobertura plena segue exigindo token de leitura próprio (A2).

Revalidação somente-leitura dos nove repositórios públicos do owner:
secret scanning e push protection habilitados em nove de nove
(A2-2026-006/A2-2026-007); só a `main` do `vtx-core` tem proteção de
branch — B-09 segue aberto nas outras oito branches padrão. Os quatro
não referenciados (`acestep-runpod`, `percept-drive`, `pub-policy` com
Pages, `tek-token`) seguem públicos com intenção não registrada, só
registrada aqui sem alteração. A VTX-302 permanece parcial nomeada
somente até as decisões A2 de Samuel: proteção de branch B-09,
intenção dos quatro não referenciados e token de leitura para alertas
no agendamento. Nenhuma visibilidade, permissão, proteção, publicação
ou segredo foi alterado; ROADMAP não muda enquanto o status efetivo
continuar pendente.

## 16. Proposta neutra dos bloqueios remanescentes — 17/12/2026

A proposta documental em
[evidência VTX-302 dos repositórios sem referência](../evidencias/vtx-302-proposta-intencao-repositorios-2026-12-17.md)
consolida, sem inferir intenção, as perguntas individuais para
`acestep-runpod`, `percept-drive`, `pub-policy` e `tek-token`;
registra a matriz dos oito repositórios com branch padrão sem proteção
(B-09); e mantém a lacuna de alertas do workflow (HTTP 403, portanto
`abertos: null`, não zero). O script e o workflow diário existentes
foram reutilizados, sem ampliação de permissões ou criação de segredo.
Dono dos três bloqueios: Samuel, com decisão A2 individual. Nenhuma
visibilidade, proteção, permissão, publicação, conta ou configuração
administrativa foi alterada. VTX-302 permanece parcial nomeada.

## 17. Endurecimento fail-closed do auditor (2026-12-17)

Rodada completa em
[evidência VTX-302 do endurecimento do auditor](../evidencias/vtx-302-endurecimento-auditor-2026-12-17.md).
Superfícies reverificadas somente-leitura sobre a `main` `a845300e`:
nove repositórios públicos do owner, secret scanning e push
protection habilitados nos nove, Pages só em `painel-central` e
`pub-policy`, B-09 aberto nas oito branches padrão sem proteção.
Auditoria adversarial do auditor com amostras sintéticas reproduziu
e fechou lacunas fail-open: atribuição não mascarada agora é achado
confirmado (placeholder óbvio fora), entrada duplicada de ZIP é lida
pelo `ZipInfo`, `.tar.gz`/`.tgz`/`.gz` aninhados são inspecionados
com teto de profundidade, entrada acima do teto ou ilegível vira
lacuna nomeada, gzip corrompido não derruba o run e endpoint de
alertas inacessível (403 do primeiro run) aparece em `lacunas` como
`abertos=null, não zero`. Amostra segue sendo amostra; ausência
absoluta não é afirmada. VTX-302 permanece parcial nomeada somente
até as decisões A2 de Samuel: B-09, intenção dos quatro não
referenciados e token de leitura para alertas. Nenhuma visibilidade,
permissão, proteção, publicação ou segredo foi alterado. A revisão independente fechou
variantes sintéticas do mesmo mecanismo (homóglifo, entidade HTML,
percent/escape JSON, CDATA/namespace XML, seta/tabela, leet,
passphrase/pwd, bearer/basic curtos, credencial URL sem usuário ou só
token, documento com outros separadores, e-mail at/dot, telefone
formatado, superfícies ecoadas por enum/nome seguro e runs divergente
da página), 29 testes no arquivo, sem sobrebloquear prosa.

## 18. Segundo endurecimento fail-closed do auditor (2026-12-17)

Rodada completa em
[evidência VTX-302 do segundo endurecimento](../evidencias/vtx-302-endurecimento2-auditor-2026-12-17.md).
Superfícies reverificadas somente-leitura sobre a `main` `9446168`:
nove repositórios públicos do owner, secret scanning e push
protection habilitados nos nove (A2-2026-006/A2-2026-007), Pages só em
`painel-central` e `pub-policy`, B-09 aberto nas oito branches padrão
sem proteção e primeiro run agendado da cobertura contínua com sucesso
(run `50063745192`). Auditoria adversarial do auditor com amostras
sintéticas reproduziu e fechou lacunas fail-open: atribuição composta
(`client_secret`/`access_token`) e chave JSON entre aspas agora contam,
máscara embutida (`abc***…`, `secrets.valor`, `<valor>`) não esconde
valor, `Basic`/JWT/CNPJ/PGP/token de serviço são achado, arquivo
aninhado é aberto pela assinatura (renomeado, `.bz2`/`.xz`, gzip de
zip, UTF-16) com 7z/rar e membro link de tar como lacuna nomeada, nome
de entrada com padrão sensível é contado sem ser ecoado, push
protection desligada/status não confirmado/branch sem proteção viram
lacuna nomeada, repositório público novo do owner fora do inventário é
achado confirmado e paginação truncada/malformada nunca sai como
total. Amostra segue sendo amostra; ausência absoluta não é afirmada.
VTX-302 permanece parcial nomeada somente até as decisões A2 de Samuel:
B-09, intenção dos quatro não referenciados e token de leitura para
alertas. Nenhuma visibilidade, permissão, proteção, publicação ou
segredo foi alterado.
Revisão independente fechou variantes sintéticas: chave camelCase
(`clientSecret`/`apiToken`), `Authorization: Token`, `ASIA`/`AIza`/
`sk-proj-`, UTF-32 sem BOM, `.zst` como lacuna, paginação sem a chave
esperada e item malformado do inventário como lacuna nomeada.

## 19. Terceiro endurecimento fail-closed do auditor (2026-12-17)

Rodada completa em
[evidência VTX-302 do terceiro endurecimento](../evidencias/vtx-302-endurecimento3-auditor-2026-12-17.md).
Superfícies reverificadas somente-leitura sobre a `main` `fc6625ed`:
nove repositórios públicos do owner, secret scanning e push
protection habilitados nos nove (A2-2026-006/A2-2026-007), Pages só em
`painel-central` e `pub-policy`, B-09 aberto nas oito branches padrão
sem proteção. Sondagem adversarial sintética reproduziu e fechou
lacunas fail-open: grafia disfarçada (chave privada em minúsculas,
padrão partido por invisível/ANSI, fullwidth) agora é normalizada só
para detectar, CPF/CNPJ sem formatação ou agrupado só conta com
dígito verificador válido, e-mail ofuscado conta, atribuição em
`X-Api-Key`/`api key`/XML/`Authorization` opaco/cookie/`encryptionKey`
conta sem disparar em `token_count`/`public_key`/`primary_key`,
credencial embutida em URL é achado, nome de entrada/artefato/
workflow/job com padrão ou e-mail não é ecoado e tipo malformado
(`protected: "false"` texto, runs sem total válido, `total_count`
divergente) vira lacuna nomeada em vez de confirmar proteção ou
total. Amostra segue sendo amostra; ausência absoluta não é
afirmada. VTX-302 permanece parcial nomeada somente até as decisões
A2 de Samuel: B-09, intenção dos quatro não referenciados e token de
leitura para alertas. Nenhuma visibilidade, permissão, proteção,
publicação ou segredo foi alterado. A revisão independente fechou
variantes sintéticas do mesmo mecanismo (homóglifo, entidade HTML,
percent/escape JSON, CDATA/namespace XML, seta/tabela, leet,
passphrase/pwd, bearer/basic curtos, credencial URL sem usuário ou só
token, documento com outros separadores, e-mail at/dot, telefone
formatado, superfícies ecoadas por enum/nome seguro e runs divergente
da página), 29 testes no arquivo, sem sobrebloquear prosa.

## 20. Revalidação watchdog e reconciliação — 18/12/2026

Rodada somente-leitura pela API do GitHub sobre a `main`
`5497da9786eec1424d5cffffa85ef08f44321c64`. O inventário atual do owner retornou os mesmos nove
repositórios públicos já catalogados: `vtx-core`,
`painel-central`, `vtx-acompanhamento`, `plataforma-projetos`,
`4medco-med-hub`, `acestep-runpod`, `percept-drive`,
`pub-policy` e `tek-token`. Nenhum novo repositório público foi
observado na listagem atual. A consulta dos metadados das nove branches
padrão confirmou `vtx-core:main` protegida e as outras oito sem
proteção: `painel-central:main`, `vtx-acompanhamento:main`,
`plataforma-projetos:master`, `4medco-med-hub:main`,
`acestep-runpod:main`, `percept-drive:main`, `pub-policy:main`
e `tek-token:main` (B-09). A API de detalhes de branch protection
retorna 403 para a integração; o campo público `protected` das
branches foi usado para esta confirmação, sem tentar alterar regras.

O workflow `.github/workflows/vtx-302-auditar-superficies.yml`
segue ativo, com permissões `contents: read`, `actions: read` e
`security-events: read`, e usa apenas `github.token`. Os dois runs
documentados foram reconsultados por ID: `49964271472`
(`workflow_dispatch`) e `50063745192` (`schedule`), ambos
`completed/success`. O run agendado permanece evidência da execução
contínua. O limite de alertas permanece explícito: os endpoints de
alertas retornaram HTTP 403 nos runs, portanto `abertos: null`
significa não consultável, não ausência de alertas. Secret scanning e
push protection 9/9 são mantidos como resultado das decisões
A2-2026-006/007 já documentadas; não foram reconfigurados nem
reexecutados nesta rodada.

A busca por PRs abertos da VTX-302 retornou zero. Branches antigas
com prefixo VTX-302 continuam no repositório, mas não há PR aberto
para completar; não foram apagadas nem reutilizadas. As pendências
continuam exatamente as quatro pendências individuais de Samuel — três decisões A2 e uma decisão de escopo/aceite: (1)
B-09 — proteção de branch nas oito branches padrão sem proteção;
(2) intenção dos quatro repositórios sem referência documental
(`acestep-runpod`, `percept-drive`, `pub-policy`,
`tek-token`); e (3) credencial de leitura para que o workflow
consulte alertas; e (4) inspeção integral de conteúdo de logs/artefatos
não comprovada pela amostragem, bloqueada nesta rodada pela proibição
de dados reais/pessoais (dono Samuel para definir escopo futuro ou
ajuste formal do aceite). Nenhuma decisão A2 foi executada nesta rodada.

Há ainda uma limitação do próprio aceite: os runs históricos amostram 1 artefato e 1 log por repositório; isso não comprova ausência absoluta de segredos, dados pessoais ou informação operacional interna em todo o conteúdo. A inspeção integral de conteúdo real não foi executada nesta rodada porque a instrução explícita limitou a execução a dados sintéticos. Dono: Samuel, para decidir em rodada separada se autoriza escopo de leitura minimizada ou se ajusta formalmente o critério; até lá, a ausência absoluta permanece não comprovada.

A VTX-302 permanece **em andamento/parcial nomeada**. O inventário,
a classificação, a cobertura somente-leitura, os testes sintéticos
do auditor e o primeiro run agendado já estão versionados nas seções
anteriores e evidências citadas; esta rodada reconcilia o retrato com
a main atual, sem alegar inspeção exaustiva nova de conteúdo de logs
ou artefatos. O ROADMAP não foi editado manualmente: status, título e
entregável efetivos não mudaram, e a tarefa permanece listada. A
paridade é conferida pelo gate oficial de qualidade no CI deste PR.

## Frequência de acesso e reuso

O registro declarado desta execução lista somente os arquivos lidos
ou reutilizados e suas funções; não infere contagens de acesso além
desta execução. Foram reutilizados o auditor e workflow existentes,
o relatório, as evidências de inventário/proposta/primeiro run e os
testes contratuais já versionados. Nenhum código novo de auditoria
foi criado. Nenhum conteúdo de repositório externo foi lido nesta
rodada, nem segredo, dado pessoal ou dado real.

Correção do revisor do PR #760: variantes sintéticas do mesmo
mecanismo escapavam do auditor (atribuição com separador só de
espaço/quebra/tabulação ou ponto e vírgula, telefone contínuo com
código do país e e-mail com o sinal de conta ℀) e foram fechadas
no mesmo auditor, sem sobrebloquear prosa nem contínuo sem país,
31 testes no arquivo. A supressão de Gitleaks sem achado
correspondente acrescentada neste PR foi removida na sincronização
sobre a `main` pós-#765; restam os fingerprints exatos do #765.

## 21. Follow-up de codificação empilhada — 18/12/2026

Na `main` `29a4b981bab19f9d48f86b37564389b77802c99f`, a sondagem sintética do mesmo auditor reproduziu uma evasão por camadas sucessivas de codificação: percent-encoding duplo/triplo, entidade HTML aninhada e escape JSON que revela outro escape na passada seguinte. O normalizador existente passou a repetir até estabilizar, com teto de cinco passadas, as decodificações de CDATA, HTML, percent-encoding ASCII e escapes `\\uXXXX`/`\\xXX`. Não foi criada uma regra de segredo separada nem qualquer ignore/supressão. O teste contratual adiciona seis positivos sintéticos (cada um exatamente um achado) e cinco controles negativos (zero achados), cobrindo também placeholder, prosa e referência de ambiente sem valor. Arquivo passa a 41 testes previstos; execução local não ocorreu porque esta frente opera somente pelo conector GitHub, sem clone. CI integral e lint devem confirmar a HEAD final exata. VTX-302 permanece parcial nomeada, com B-09, intenção dos quatro repositórios, credencial de leitura de alertas e escopo de logs/artefatos inalterados sob responsabilidade de Samuel. Evidência: `docs/evidencias/vtx-302-followup-codificacao-empilhada-2026-12-18.md`. ROADMAP sem edição, pois status/título/entregável não mudaram; paridade pelo gate oficial de qualidade.

Revisão corretora (rodada 09:05): a sondagem limitada só sintética reproduziu escape além do teto inicial de cinco passadas e com sinal de percentual/e-comercial/dígitos em largura cheia, que só viravam ASCII depois da decodificação; o mesmo normalizador passou a oito passadas com NFKD dentro do laço, sem sobrebloquear placeholder, prosa, referência sem valor nem percentual comum (10 positivos e 8 controles negativos no contrato, chave/valor montados em tempo de execução; 41 testes no arquivo). O CI vermelho inicial (`lint-markdown` MD012 e `qualidade`) é corrigido neste mesmo PR pelo revisor. Parcial nomeada e pendências de Samuel inalteradas, incluindo alertas 403 como lacuna, nunca zero.

Revisão corretora (rodada 09:50, redespacho): sincronização em união sem reversão sobre a `main` pós-#773/#783/#782/#792/#784/#786/#772 e sondagem limitada só sintética do pacote retido do produtor fecharam no mesmo auditor, sem duplicar achado, esquema `Authorization` com separador colado, `Digest` com parâmetros por espaço e parâmetro de assinatura/token direto, chaves de frase/seed/valor de HMAC/MAC/material, `pass_code`, `pass`/chave qualificados de keystore/carteira/cofre/certificado/TLS/PEM/DER, metadado de formato com valor opaco, separador símbolo fraco e de apresentação por categoria/dobra exigindo cara de credencial, ternário com referência genérica/invertido e `join` com gerador/`map`, sem sobrebloquear referência, prosa, enumeração, `catch_phrase`, `key_value`/`hash_value` nem `public_key_pem` (52 positivos exatamente um achado, 16 controles negativos; 43 testes no arquivo). Parcial nomeada e pendências de Samuel inalteradas, incluindo alertas 403 como lacuna, nunca zero.

## 22. Follow-up de plural e rotação — 18/12/2026

Na `main` `f69217f7ccf8349a2818527b359450f705571e67` (merge do
PR #785), a sondagem limitada só sintética do mesmo auditor
reproduziu escapes do mesmo mecanismo, fechados no mesmo auditor
sem duplicar achado: plural conhecido da chave e metadado no
plural com valor opaco, sufixo de rotação após chave qualificada,
`Digest` com separador `;`/`|`/`&` colado entre parâmetros, chave
composta com separador fraco interno, cabeçalho de chave privada
com ponto ou hífen, encadeamento opcional na referência com
literal de reserva ou ternário e comentário entre fragmentos da
concatenação, sem sobrebloquear `public_keys`/`verification_keys`,
contagem, `key_1` genérico, `host|key`, cabeçalho público,
referência sem literal, prosa nem placeholder (40 positivos
exatamente um achado, 23 controles negativos; suíte do arquivo
45/45 local em árvore simulada, `py_compile` ok, ruff indisponível
local declarado). Evidência:
`docs/evidencias/vtx-302-followup-plural-rotacao-2026-12-18.md`.
Parcial nomeada e pendências de Samuel inalteradas: B-09, intenção
individual dos quatro repositórios, credencial de leitura para
alertas (403 segue lacuna, nunca zero) e escopo de logs/artefatos.
ROADMAP fora do diff, paridade pelo gate qualidade.

Revisão corretora (PR #798, rodada 09:50): sincronização em
união sem reversão sobre a `main` pós-#794 e sondagem limitada
só sintética fecharam no mesmo auditor, sem duplicar achado,
rotação de ambiente/backup/letra única/encadeada, código com
qualificador em qualquer posição, `Digest` com separador
`/`/`#`/`+`/`:` colado, chave composta com separador fraco
`~`/`*`/`+`/`#`/`@`, cabeçalho privado com `+`/`/`/`~`/`::` e 3+
hífens, colchete opcional e comentário `/** */`/HTML/`--`/após o
operador na concatenação, sem sobrebloquear
`public_keys`/`primary_key_a`/`host~key`/cabeçalho
público/`codigo_de_barras`/`status_code`/prosa (30 positivos
exatamente um achado, 33 controles negativos; 46 testes no
arquivo). Parcial nomeada e pendências de Samuel inalteradas,
incluindo alertas 403 como lacuna, nunca zero.

Revisão corretora (PR #798, rodada 12:35):
Revisão corretora independente (PR #798, rodada watchdog 12:35): HEAD
despachada 745b657ff14c5819b6952f29fc7d071d5fe4eb6b com CI 22/22 verde e
0 comentários/reviews reconciliada sem duplicar; main avançou para
26c864ac4e06f547fd979dd8e13a3c9a73f64303 (merge do PR #802, após o #799), sincronizada em união sem reversão. O CI da HEAD intermediária
ficou vermelho só na intermitência conhecida do sandbox VTX-147 da main
(ponto de montagem na cópia do runner, fora deste diff), reexecutado na
mesma HEAD. Sondagem limitada só sintética reproduziu escapes restantes
do mesmo mecanismo e fechou no mesmo auditor sem duplicar achado: plural
restante (hmac_digests, pins, passphrases, apikeys), rotação de
região/cor/ordinal/ambiente (api_key_eu, api_key_blue, api_key_first,
api_key_sandbox, api_key_fallback, api_key_v2a), Digest com separador
colado restante, chave composta com separador fraco restante, cabeçalho
privado com outra pontuação colada e cerca de asterisco/igual, colchete
opcional com crase e referência entre parênteses com literal de
reserva/ternário, sem sobrebloquear
public_keys/primary_key_eu/host!key/cabeçalho público/referência de host
ou pública/prosa (57 positivos exatamente um achado, 21 controles
negativos; 47 testes no arquivo, suíte local em árvore simulada, ruff
indisponível local declarado, lint no CI). Parcial nomeada em andamento
preservada, etiqueta precisa do Samuel e pendências de Samuel
inalteradas (B-09, intenção dos quatro repositórios, credencial de
leitura de alertas com 403 como lacuna nunca zero e escopo de
logs/artefatos). Só sintético; sem A2 executada, custo, publicação,
segredo, dado real ou pessoal nem mudança administrativa.

Revisão corretora (PR #798, rodada 13:50, redespacho): do revisor independente (rodada 13:50, redespacho)
Revisão corretora independente (PR #798, rodada watchdog 13:50,
redespacho após revisores interrompidos): HEAD despachada
`9708afb4` sobre a `main` `26c864ac` (atrás 0), 0
comentários/reviews e etiqueta `precisa do Samuel`
reconciliados sem duplicar veredito/merge; CI 20 verdes e
`qualidade`/`ci-required` vermelhos só no Gitleaks (2 achados,
gate global: varre todas as refs e derrubava também os PRs
800/801/803/804): falso positivo da evidência do PR #804,
SHA público da `main` na mesma linha da palavra
`sourcegraph`; fingerprints exatos dessa nota e união
dos já registrados pelo revisor do #804
(inclusive cross-branch VTX-081/VTX-227) no `.gitleaksignore`, sem afrouxar regra
alguma e sem fingerprint sem achado correspondente. Sondagem limitada só sintética (40
casos no contrato) reproduziu escapes restantes do mesmo
mecanismo e fechou no mesmo auditor sem duplicar achado:
rotação cor/ordinal/canary/shadow/direção e ano com letra
(`api_key_red`, `api_key_third`, `api_key_canary`,
`api_key_shadow`, `api_key_north`, `api_key_2026a`), plural
`totps`/`otps`, `Digest` com separador `_`/`-`/`=` e
colchete/parêntese colado, chave composta com separador
colchete/parêntese/chave/aspa (`api<key=`, `api[key=`,
`api'key=`), cerca de sublinhado/mais/barra no cabeçalho
privado e referência com parênteses duplos ou segmento
opcional após a chave, sem sobrebloquear
`public_key_red`/`primary_key_third`/`host<key`/cabeçalho
público/referência pública ou de host/contagem/
`codigo_de_barras` (32 positivos exatamente um achado, 8
controles negativos; 48 testes no arquivo, suíte local em
árvore simulada 48/48, `py_compile`/YAML/JSONL ok, ruff
indisponível local declarado, lint no CI). Declaração de
reuso do revisor: reaproveitados e úteis o auditor, o
contrato sintético, esta evidência, o relatório, mestre/diário,
INDEX, o `.gitleaksignore` de fingerprints exatos e o esquema
do registro de frequência; nenhum arquivo novo além dos já no
pacote e do fingerprint; lacuna procurada e não achada além
das variantes acima. Parcial nomeada `em andamento`
preservada, etiqueta `precisa do Samuel` e pendências de
Samuel inalteradas (B-09, intenção dos quatro repositórios,
credencial de leitura de alertas com 403 como lacuna nunca
zero e escopo de logs/artefatos). Só sintético; sem A2
executada, custo, publicação, segredo, dado real ou pessoal
nem mudança administrativa.

Revisão corretora independente (PR #798, rodada watchdog
14:20 de 2026-12-18, redespacho): HEAD despachada
`ac2e55f8` sobre a `main` `26c864ac` (atrás 0), 0
comentários/reviews e etiqueta `precisa do Samuel`
reconciliados sem duplicar veredito/merge; CI com
`unittest`/`qualidade`/`ci-required` vermelhos pela nota
da rodada 13:50 com indentação quebrada no diário e no
mestre (YAML inválido, 9 falhas e 25 erros em cascata no
`unittest`), corrigida neste PR sem tocar
`.gitleaksignore` nem outros PRs. Sondagem limitada só
sintética (45 casos no contrato) reproduziu escapes
restantes do mesmo mecanismo e fechou no mesmo auditor
sem duplicar achado: rotação cor/ordinal/ambiente/estado
restante (`api_key_yellow`, `api_key_fifth`,
`api_key_preview`, `api_key_standby`, `api_key_vault`),
plural abreviado `pwds`/`creds`/`auths`/`bearers`,
`Digest` com separador aroba/aspa colado, chave composta
com separador `&`/vírgula (`api&key=`, `api,key=`), cerca
de ponto/dois-pontos/barra vertical/aroba no cabeçalho
privado e referência com índice opcional após a chave,
sem sobrebloquear `public_key_yellow`/
`primary_key_fifth`/host com separador/cabeçalho
público/referência pública/contagem/`codigo_de_barras`
(34 positivos exatamente um achado, 11 controles
negativos; 49 testes no arquivo, suíte local em árvore
simulada, `py_compile`/YAML/JSONL ok, ruff indisponível
local declarado, lint no CI). Declaração de reuso do
revisor: reaproveitados e úteis o auditor, o contrato
sintético, esta evidência, o relatório, mestre/diário,
INDEX e o esquema do registro de frequência; nenhum
arquivo novo além dos já no pacote; lacuna procurada e
não achada além das variantes acima. Parcial nomeada
`em andamento` preservada, etiqueta `precisa do Samuel`
e pendências de Samuel inalteradas (B-09, intenção dos
quatro repositórios, credencial de leitura de alertas
com 403 como lacuna nunca zero e escopo de
logs/artefatos). Só sintético; sem A2 executada, custo,
publicação, segredo, dado real ou pessoal nem mudança
administrativa.

Revisão corretora independente (PR #798, drenagem
pós-gitleaks da rodada watchdog 14:20 de 2026-12-18, teto
de trabalho em andamento de Samuel às 14:49): HEAD
despachada `74b43729` já corrigida e pronta, 0
comentários/reviews reconciliados sem duplicar; o PR #805
mesclou os dois fingerprints exatos dos falsos positivos
cross-branch na `main` `0eee229e`, e esta revisão
sincroniza em união sobre essa `main` sem reversão,
removendo os fingerprints obsoletos só da branch e
mantendo os dois da `main` no `.gitleaksignore`, sem
afrouxar regra. Sondagem limitada só sintética reproduziu
escapes restantes do mesmo mecanismo e fechou no mesmo
auditor sem duplicar achado: rotação cor/ordinal/direção
composta/estado/escopo restante (`api_key_brown`,
`api_key_sixth`, `api_key_northeast`, `api_key_active`,
`api_key_failover`, `api_key_central`, `api_key_marrom`,
`api_key_sexta`) e cerca de circunflexo/cifrão/porcento/
exclamação/interrogação no cabeçalho privado, sem
sobrebloquear `public_key_brown`/`primary_key_sixth`/
`public_key_central`/cabeçalho público/contagem/
`codigo_de_barras`/`hash`/`cert` sozinhos (67 positivos
exatamente um achado, 12 controles negativos; 50 testes
no arquivo, suíte local em árvore simulada 50/50,
`py_compile`/YAML/JSONL ok, ruff indisponível local
declarado, lint no CI). Declaração de reuso do revisor:
reaproveitados e úteis o auditor, o contrato sintético,
esta evidência, o relatório, mestre/diário, INDEX, a
evidência do PR #805 e o esquema do registro de
frequência; nenhum arquivo novo além dos já no pacote e
dos vindos da `main` na sincronização; lacuna procurada
e não achada além das variantes acima. Parcial nomeada
`em andamento` preservada, etiqueta `precisa do Samuel`
e pendências de Samuel inalteradas (B-09, intenção dos
quatro repositórios, credencial de leitura de alertas
com 403 como lacuna nunca zero e escopo de
logs/artefatos). Só sintético; sem A2 executada, custo,
publicação, segredo, dado real ou pessoal nem mudança
administrativa.

Revisão corretora independente (PR #798, drenagem 16:05 da
rodada watchdog de 2026-12-18, teto de trabalho em
andamento de Samuel às 14:49): HEAD despachada `bd4555aa`
atrás 0 sobre a `main` `bbb5e973`, 0 comentários/reviews e
etiqueta `precisa do Samuel` reconciliados sem duplicar.
Sondagem limitada só sintética reproduziu escapes restantes
do mesmo mecanismo e fechou no mesmo auditor sem duplicar
achado: ordinal restante (`api_key_thirteenth`,
`api_key_primeira`), estado/escopo restante
(`api_key_pending`, `api_key_revoked`, `api_key_latest`,
`api_key_shared`), direção em português (`api_key_norte`,
`api_key_nordeste`), cerca de pontuação restante no
cabeçalho privado e plural `autorizacoes`, sem
sobrebloquear `public_key_primeira`/
`primary_key_thirteenth`/cabeçalho público/contagem
(41 positivos exatamente um achado, 10 controles
negativos; 51 testes no arquivo, suíte local em árvore
simulada 51/51, ruff indisponível local declarado, lint no
CI). Parcial nomeada `em andamento` preservada, etiqueta
`precisa do Samuel` e pendências de Samuel inalteradas
(B-09, intenção dos quatro repositórios, credencial de
leitura de alertas com 403 como lacuna nunca zero e escopo
de logs/artefatos). Só sintético; sem A2 executada, custo,
publicação, segredo, dado real ou pessoal nem mudança
administrativa.

Revisão corretora independente (PR #798, drenagem 16:35 da
rodada watchdog de 2026-12-18, teto de trabalho em
andamento de Samuel às 14:49): HEAD despachada
`ee02033b` atrás 0 sobre a `main` `32520d2a`, CI 22/22
verde, 0 comentários/reviews e etiqueta
`precisa do Samuel` reconciliados sem duplicar.
Sondagem limitada só sintética reproduziu escapes
restantes do mesmo mecanismo e fechou no mesmo auditor
sem duplicar achado: rotação ordinal/cor/estado/escopo
restante (`api_key_twentyfirst`, `api_key_amarela`,
`api_key_expirada`, `api_key_system`), sufixo
palavra+número (`api_key_alpha2`), plural
`autenticacoes` e cerca de e-comercial no cabeçalho
privado, sem sobrebloquear
`public_key_amarela`/`primary_key_twentyfirst`/
cabeçalho público/contagem/`api_key_last4` (50
positivos exatamente um achado, 8 controles negativos;
52 testes no arquivo, suíte local em árvore simulada
52/52, `py_compile` ok, ruff indisponível local
declarado, lint no CI). Declaração de reuso do revisor:
reaproveitados e úteis o auditor, o contrato sintético,
esta evidência, o relatório, mestre/diário, INDEX e o
esquema do registro de frequência; lacuna procurada e
não achada além das variantes acima. Frequência em
união 468 registros ids únicos, `.gitleaksignore` da
`main` como está, diário com uma entrada
`em andamento`, mestre só com a nota da VTX-302 e
ROADMAP fora do diff, com paridade pelo gate
qualidade. Parcial nomeada preservada e pendências de
Samuel inalteradas (B-09, intenção dos quatro
repositórios, credencial de leitura de alertas com 403
como lacuna nunca zero e escopo de logs/artefatos). Só
sintético; sem A2 executada, custo, publicação,
segredo, dado real ou pessoal nem mudança
administrativa.
