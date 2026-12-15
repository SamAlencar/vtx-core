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
