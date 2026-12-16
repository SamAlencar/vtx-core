# Evidência — VTX-190: pre-commit com Gitleaks no template

Data: 2026-12-16. Base: main em a18e87ad5969c4579becf144342bf20445f43926 (73 pendentes, pós-VTX-143; produção sobre d9f7a08b, ressincronizada na revisão).

## Lacuna observada

- O diário de 2026-12-07 já registrava a VTX-190 concluída e ela já
  estava fora do ROADMAP gerado; o mestre
  seguia defasado em a fazer. Registrar em andamento regrediria o
  status efetivo e quebraria a paridade do ROADMAP.

- A raiz já possui .pre-commit-config.yaml com gitleaks pinado em v8.30.1,
  mesma versão declarada no job qualidade do CI.
- scripts/sincronizar_regras.py já inclui o arquivo raiz em GERIDOS, e o
  bootstrap executa esse sincronizador para todos os tipos.
- templates/projeto/README.md já documenta pip install pre-commit,
  pre-commit install, Gitleaks 8.30.1 e a proibição de --no-verify.
- O teste test_pre_commit_gitleaks_em_todos_os_tipos já verifica o
  artefato gerado em python/web/site/api, mas a fonte em
  templates/projeto/ não existia.

## Alteração deste PR

- Adiciona templates/projeto/.pre-commit-config.yaml idêntico à
  configuração da raiz, preservando o pin existente.
- Reforça o teste para comparar a configuração do template com a fonte
  raiz, mantendo a verificação existente do bootstrap nos quatro tipos.
- Inventaria o arquivo novo em `templates/INVENTARIO.json` (esqueleto
  python, `arquivos_geridos`), correção do revisor após o `unittest`
  apontar arquivo não inventariado; sem bump de versão do esqueleto,
  pois o arquivo já era distribuído aos projetos gerados via GERIDOS.
- Não altera scripts/bootstrap_projeto.sh, pois a distribuição já ocorre
  pela lista GERIDOS e foi coberta pelo teste existente.
- Não altera workflow, permissões, versão de Gitleaks, hooks globais ou
  configurações de repositórios externos.

## Verificação e limites

Aceite conferido na revisão independente contra o mestre: projeto
gerado pelo bootstrap com `.pre-commit-config.yaml` e gitleaks na mesma
versão do CI (8.30.1), README do cliente documentando a instalação e
teste de bootstrap conferindo o arquivo nos quatro tipos
(python/web/site/api), com paridade byte a byte entre template e raiz.
A frente produtora não rodou testes locais nem o gerador; a verificação
executável é o CI deste PR na HEAD final exata, citado no veredito.
Sem clone executado, instalação, conta, credencial, segredo, custo,
dado pessoal, A2 ou alteração administrativa. ROADMAP conferido
somente pelo gerador oficial `scripts/gerar_roadmap.py` a partir de
arquivos obtidos pela API: saída idêntica à versionada (73 pendentes),
sem edição manual nem mudança de contagem — é reconciliação formal do
mestre com o diário de 2026-12-07, fechando a lacuna da fonte no
template. Status `concluído` no mestre
e no diário (uma entrada). Produtor não mescla o próprio PR; merge
sequencial da coordenação após o veredito.
