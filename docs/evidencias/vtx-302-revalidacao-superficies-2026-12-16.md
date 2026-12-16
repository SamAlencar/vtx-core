# VTX-302 — revalidação das superfícies públicas (2026-12-16)

Data da coleta: 2026-12-16. Método: somente leitura pela API/conector GitHub; nenhuma clonagem, autenticação em serviços externos, leitura de secrets, alteração de repositório externo, permissão, visibilidade ou publicação.

## 1. Repositórios e referências públicas

| Repositório | Visibilidade/API | Branch padrão | Branches observadas | Classificação |
|---|---|---|---:|---|
| `SamAlencar/vtx-core` | public | `main` | Pelo menos 300 refs (três páginas de 100; a terceira também veio completa) | **Interno exposto**: backlog, decisões, instruções, documentação de produto e metadados de trabalho |
| `SamAlencar/painel-central` | public | `main` | 2 | **Público por desenho**, mas payload publicado contém campos operacionais além da lista mínima descrita no README |
| `SamAlencar/vtx-acompanhamento` | public | `main` | 6 | **Interno exposto**: o README o descreve como privado e o repositório contém PRD/contratos experimentais |

Os nomes de branches, commits, PRs e execuções também são metadados públicos. A contagem do vtx-core é um limite inferior: foram consultadas as páginas 1–3 de 100 refs, e a terceira página ainda estava cheia; não se afirma contagem total.

## 2. Workflows e cobertura de varredura

| Repositório | Workflows inspecionados | Gitleaks encontrado no workflow? | Observação |
|---|---|---|---|
| vtx-core | `.github/workflows/testes.yml`, `supply-chain.yml`, `vtx-249-verificar-painel.yml` | **Sim**, em `testes.yml` | `supply-chain.yml` gera SBOM CycloneDX e executa OSV-Scanner; não substitui varredura de segredos |
| painel-central | `atualizar.yml`, `pages.yml`, `validar.yml` | **Não** | Três workflows sem referência a Gitleaks |
| vtx-acompanhamento | `docs.yml` | **Não** | Workflow de testes sem referência a Gitleaks |

SHAs dos arquivos inspecionados:
- vtx-core: `testes.yml` 3d50d1c; `supply-chain.yml` 4c49ef3; `vtx-249-verificar-painel.yml` 7719161.
- painel-central: `atualizar.yml` d331e0b; `pages.yml` edc5472; `validar.yml` 27ff0ed.
- vtx-acompanhamento: `docs.yml` 0f9e94f.

## 3. Execuções e artefatos observados

| Repositório | Execução recente de sucesso | Jobs | Artefatos listados |
|---|---|---:|---:|
| vtx-core | `testes` #2840, run 49716493435, SHA `d9f7a08b0c0e870f52532a290169635ab4ecb480` | 18/18 | 375 |
| vtx-core | `supply-chain` #358, run 49716493443, mesmo SHA | 1/1 | Incluído na contagem de 375 |
| painel-central | `Atualizar dados do painel` #170, run 49533989273, SHA de entrada `faa94d5762250b5adf9d546a63ec33ba22ea1b42` | 3/3 | 1 |
| vtx-acompanhamento | `tests` #22, run 49444462375, SHA `a3af12f8e8501236ad51c358f3d3b1eab4d00e5d` | 1/1 | 0 |

Detalhes do inventário de artefatos:
- vtx-core: API retornou 375 artefatos em quatro páginas; todos os nomes seguem `sbom-cyclonedx-<sha>`, cada um com 21.167 bytes; total informado/calculado 7.937.625 bytes. Os metadados foram enumerados, mas o conteúdo ZIP dos artefatos não foi extraído nem inspecionado.
- painel-central: um artefato `github-pages`, 19.900 bytes, associado ao run #170. A API retornou `expires_at=2026-12-16T11:55:12Z` junto com `expired=false`; a divergência deve ser revalidada, sem inferir disponibilidade atual.
- vtx-acompanhamento: nenhum artefato listado na consulta.

A execução `testes` do vtx-core no SHA citado terminou com sucesso nos 18 jobs, incluindo `qualidade`, `unittest` e `ci-required`. A execução `supply-chain` também terminou com sucesso. No painel, os jobs `gerar`, `publicar / build` e `publicar / deploy` terminaram com sucesso. No acompanhamento, `preview-and-generator-tests` terminou com sucesso.

## 4. Payload público do painel

A leitura estrutural de `modulos/vtx.json` (blob `525fcc8`) confirmou campos de topo `id`, `nome`, `agente`, `resumo`, `exemplo`, `fonte`, `status`, `saude`, `atualizado_em`, `projetos`, `prazos`, `rotinas`, `aguardando_samuel`, `atividade`, `links` e `avisos`. Os nomes dos campos foram registrados sem reproduzir seus valores. O módulo `scripts/sanitizar.py` (blob `ab23f2a`) usa padrões/termos bloqueados e sanitização textual; não foi identificada allowlist semântica explícita de campos. Isso mantém o achado B-02: filtro por padrões não garante que conteúdo operacional seja apropriado para publicação.

## 5. Achados novos e encaminhamento

1. **B-04 — alto: cobertura de segredo não demonstrada nos outros dois repositórios públicos.** Os workflows consultados de painel-central e vtx-acompanhamento não contêm Gitleaks. Os testes verdes desses repositórios não demonstram varredura do histórico. Encaminhamento: definir e aprovar cobertura de secret scanning por repositório e evidência por SHA; esta auditoria não altera workflows externos.
2. **B-05 — médio: inventário de artefatos cresceu e permanece sem inspeção de conteúdo.** Há 375 SBOMs no vtx-core e um artefato Pages no painel. A listagem de metadados não comprova ausência de segredo, PII ou informação interna no conteúdo. Encaminhamento: estabelecer revisão de conteúdo/retention e conferir a divergência de expiração do Pages antes de qualquer mudança operacional.
3. **B-06 — médio: grande superfície de metadados de branches no vtx-core.** Pelo menos 300 refs são enumeráveis publicamente; nomes de branches revelam tarefas e linhas de trabalho. Encaminhamento: tratar nomes e histórico como públicos; eventual arquivamento/remoção exige fluxo próprio e autorização, não executados aqui.

## 6. Limites da validação

- Não foram baixados ou lidos logs brutos, conteúdo de SBOM/Pages ZIP, secrets, dados de conta, permissões de usuário, sessões ou configurações privadas.
- Não foi executada varredura integral de conteúdo de cada commit/branch dos três repositórios. A evidência de Gitleaks observada pertence ao workflow do vtx-core e ao SHA/run identificados; não é prova global.
- Portanto, **não se afirma ausência absoluta de segredos, PII ou informação confidencial** nos históricos, logs, artefatos ou sites. Os riscos observados foram registrados com classificação e tratamento recomendado.
- Nenhuma visibilidade, permissão, workflow externo, conteúdo publicado, domínio, conta ou artefato foi alterado. Mudanças desse tipo permanecem sujeitas à decisão A2 de Samuel.

Conclusão: o inventário e a classificação das superfícies verificadas foram atualizados; a VTX-302 permanece **em andamento/parcial** até haver cobertura de secret scanning e inspeção de logs/artefatos suficiente para sustentar conclusão sem extrapolar a evidência.
