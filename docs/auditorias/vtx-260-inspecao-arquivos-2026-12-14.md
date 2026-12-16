# VTX-260 — inspeção individual e verificações por GitHub/API

- Data de registro: 2026-12-14 (consultas GitHub em UTC avançaram para 2026-12-15).
- Repositório: `SamAlencar/vtx-core`.
- Base sincronizada: `main` em `11cb410355af3b30172f404c272a8ab65d61b6cf`.
- Referência anterior: `b8bfca635ea66a4ad4719b62fb1bfb7069380ea7`.
- Natureza: incremento parcial, somente leitura quanto ao sistema auditado; este PR apenas registra evidências e reconcilia backlog. Não é auditoria integral, pentest, certificação ou ensaio de produção.

## 1. Comparação e limites de escopo

GitHub Compare API entre a referência anterior e a main atual: **41 commits à frente, 0 atrás e 71 arquivos no diff agregado**. A contagem anterior de 38 commits/60 arquivos foi superada pela integração posterior de PRs; esta rodada usa a HEAD atual acima.

Não se deve interpretar a lista como 71 arquivos pertencentes à VTX-260. O diff contém entregas independentes. Permanecem fora da inspeção técnica desta tarefa, sem revisão de mérito nem alteração:
- F11 / VTX-249 / painel e acompanhamento;
- F13 / BIM-IFC, sandbox e roteamento LLM;
- F10 / `scripts/arsenal`;
- VTX-300 / catálogo, proveniência e INDEX;
- VTX-302 / exposição pública e classificação;
- VTX-303 / gate de cobertura;
- outras entregas independentes em conexões, templates e projetos.

`knowledge/ROADMAP.md` é artefato gerado. Não foi editado manualmente. O status efetivo de VTX-260 permanece `em andamento`.

## 2. Inspeção individual — arquivos de governança/qualidade

Cada caminho abaixo foi obtido da árvore/compare do GitHub e lido individualmente pela API na base `11cb410355af3b30172f404c272a8ab65d61b6cf`. SHA é o blob retornado pela API.

| Item | Arquivo | Blob SHA | Resultado / limite |
|---|---|---|---|
| Feito | `.github/workflows/testes.yml` | `f979d6987ef8667c05e9eb7ed0ec8cf0e2b4fc8c` | Jobs Python, Markdown, npm audit, templates e qualidade; permissões de leitura; `ci-required` agrega os jobs obrigatórios. Execução comprovada apenas pelos runs listados abaixo. |
| Feito | `.github/rulesets/protecao-main.json` | `e5b3cc19668c4e46dbc47c1dd34792933f98f883` | Regras versionadas exigem squash e checks não estritos; comparar com ruleset efetivo revela A-12. |
| Feito | `.github/hooks/bloquear_segredo.py` | `9ba18f7c20a41afc276adf5079ce181da68928df` | Leitura do contrato fail-closed, envelope de payload e padrões de segredo/comandos Git. Não houve execução local do hook/editor. |
| Feito | `.github/prompts/auditar-repositorio.prompt.md` | `1c031a20861366bfe4a026cfdab8a78ea103d49e` | Prompt exige 100% dos arquivos alterados, comandos disponíveis, separação de evidência/hipótese e proíbe escrita pelo auditor. |
| Feito | `knowledge/processos/auditoria-periodica.md` | `e8a32a4f095e8bd3047392dbe141e3351dbb9d71` | Fonte normativa lida: escopo, cadência, amostragem, severidade, limites e relatório. |
| Feito | `AGENTS.md` | `013bd0f1f69cae30e9fedff5a457a593aa0cd7a3` | Regras A0–A3, separação produtor/verificador, sem merge do produtor e sem custo/produção sem autorização. |
| Feito | `SECURITY.md` | `e432c1ac68400d808b0836f990c124b4878f6c8a` | Escopo limitado ao repositório; não autoriza testes em terceiros/produção; reporte privado condicionado à disponibilidade GitHub. |
| Feito | `.pre-commit-config.yaml` | `e474621fe82ae480b33b654b2dd5e0873c1d50ea` | Hook Gitleaks v8.30.1; o ambiente transitivo do pre-commit permanece fora do uv.lock, como o workflow documenta. |
| Feito | `pyproject.toml` | `2954a84f5c06511e91738ccc53ddf03c26411da3` | Python >=3.12; dependências e ferramentas pinadas; configuração de cobertura VTX-303 é disjunta e não foi alterada. |
| Feito | `backlog/SCHEMA.md` | `bf2196153ffb474f01c407e5fb294712e2a26a49` | Regras de status efetivo mestre/diário e campos público/privado. |
| Feito | `scripts/backlog_lib.py` | `375ec916bb26222f6dc9a597c1720e4c7fd24f65` | Loader YAML recusa chaves duplicadas; status efetivo deriva dos diários ordenados. |
| Feito | `scripts/validar_backlog.py` | `a00b2a76e7592035953fd27bf87b16417fce08b2` | Validação de schema, IDs, entregáveis e INDEX; leitura estática, sem alegar execução local. |
| Feito | `scripts/verificar_links.py` | `3f8efef533556bfb5d8251f8a4ef5cd19c5b124f` | Validação de links relativos, âncoras e confinamento à raiz; leitura estática. |
| Feito | `scripts/gerar_roadmap.py` | `fa805e1a1ee8dc41cf538226c58e8d51409bfc9d` | Gera ROADMAP a partir do status efetivo; paridade é verificada no job qualidade. |
| Feito | `tests/test_qualidade.py` | `c8b471cf23a0e5b335595133c7f2dda245afeefc` | Testes de contrato para backlog, INDEX e links quebrados; execução somente quando incluída no unittest do CI. |
| Feito | `tests/test_validar_backlog_duplicados.py` | `557254d85b1b317fb6eaf5466319232fc35b12b2` | Testes para IDs/chaves duplicadas no diário/mestre; execução somente via CI. |
| Feito | `tests/test_markdownlint.py` | `680f9d3e0137fff8c19fd77f512fa8e2ef211547` | Contrato da configuração/ignores do Markdownlint; não prova execução local. |
| Feito | `tests/test_verificar_links.py` | `1bd35eb1725343979b7aee6319a55f876c86bb47` | Testes de âncoras, links relativos e escape da raiz; execução via CI. |
| Feito | `tests/test_security_policy.py` | `99411308359437d7d119d777b02d9ca0d08f1a6b` | Contrato documental do SECURITY.md; execução via CI. |
| Feito | `docs/auditorias/vtx-260-validacao-parcial-2026-12-14.md` | `78e4073116437633d011ba79a9f61ae24c75a2b1` | Relatório anterior lido; preservadas as limitações já declaradas. |

A leitura individual não significa que todo o diff agregado foi inspecionado: os caminhos fora da VTX-260 foram explicitamente separados acima. O restante do diff, não listado como inspeção VTX-260, não recebe aprovação técnica nesta rodada.

## 3. Testes e verificações operacionais possíveis

| Item | Estado | Evidência / limite |
|---|---|---|
| Ref de main | Feito | API `refs/heads/main` → `11cb410355af3b30172f404c272a8ab65d61b6cf`. |
| Compare | Feito | 41 commits à frente, 0 atrás, 71 arquivos no diff. |
| Workflow pós-merge | Feito | Run `49440435955` foi executado na HEAD-base anterior `540948efca7f467f13e8a74327a617f59c24684d`, com **18/18 success**. A main avançou para `11cb410355af3b30172f404c272a8ab65d61b6cf`; run push `49441129453` concluiu success com **18/18 jobs**. O CI deste PR validará a HEAD sincronizada atual. |
| CI PR #344 | Feito | Run `49439669395`, HEAD `ccfea4617c4bb2df6e95ff37628ea696c518827f`, **18/18 success**. |
| Amostras em datas distintas | Parcial | Run `49178629610` em 13/12: 12/12 success; `49331124712` em 14/12: 12/12 success; `49440435955` em 15/12: 18/18 success. Três datas consecutivas confirmam execuções bem-sucedidas nesses pontos, mas não sustentam tendência mensal, taxa estatística de falha ou estabilidade longitudinal. |
| Ruleset efetivo | Feito | API retornou ruleset 29515867 ativo, sem bypass; exige PR, bloqueia exclusão/non-fast-forward e exige unittest, lint-python, qualidade e ci-required com checks estritos. |
| Divergência A-12 | Confirmado / encaminhado | Ruleset versionado declara squash apenas e checks não estritos; ruleset efetivo permite merge/squash/rebase e checks estritos. Não corrigido aqui: pertence à VTX-250. |
| Status combinado | Parcial | Endpoint de commit statuses não retornou status entries; a evidência de CI foi obtida diretamente dos workflow runs/jobs, não desse endpoint. |

## 4. Pendências nomeadas

- **Testes locais:** não executados nesta sessão; a rota disponível foi GitHub/API. Não alegar `git status`, `git diff --check`, unittest, ruff, mypy, Gitleaks ou Markdownlint local.
- **Restauração real:** pendente; não houve backup restaurado em ambiente isolado, nem medição de RPO/RTO.
- **Integrações externas:** pendentes; nenhum endpoint/conta/credencial de terceiro ou ambiente de cliente foi exercitado. Configuração e workflow não comprovam integração funcional.
- **Runtime/editor/push controlado:** pendente; leitura de hook e CI não substitui teste real do editor, hook instalado ou tentativa de push em ambiente controlado.
- **Longitudinal:** parcial; três datas consecutivas com runs verdes, insuficientes para tendência mensal, e não há separação completa de fila, retries e cancelamentos em série representativa.
- **A-12:** permanece encaminhado à VTX-250; não alterar ruleset nem permissões nesta tarefa.
- **Revisão independente:** aguardando @tzu-vtx na HEAD exata do PR desta rodada.

## 5. Backlog, diário e ROADMAP

VTX-260 permanece **em andamento/parcial**. O diário e o mestre registram esta rodada sem promover status. `knowledge/ROADMAP.md` não foi editado manualmente: o gerador oficial deriva o conteúdo do status efetivo e o job qualidade executa `scripts/gerar_roadmap.py` seguido de `git diff --exit-code -- knowledge/ROADMAP.md`. A execução verde do job qualidade no run `49440435955` confirma a paridade da base anterior `540948efca7f467f13e8a74327a617f59c24684d`, não a paridade da main atual nem da branch deste PR. A main atual tinha run `49441129453` em andamento; o CI deste PR deverá confirmar a paridade na HEAD final.

## 6. Salvaguardas

Sem A2, custo, publicação, deploy, dados pessoais, credenciais, mudanças administrativas, alteração de permissões, alteração de ruleset ou integração externa. Nenhuma execução local foi alegada. O produtor não mescla o próprio PR.
