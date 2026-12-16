# Evidência — VTX-190: pre-commit com Gitleaks no template

Data: 2026-12-16. Base: main em 025e7a14ac569f8dc908ac7854ff098c3b60895a.

## Lacuna observada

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
- Não altera scripts/bootstrap_projeto.sh, pois a distribuição já ocorre
  pela lista GERIDOS e foi coberta pelo teste existente.
- Não altera workflow, permissões, versão de Gitleaks, hooks globais ou
  configurações de repositórios externos.

## Verificação e limites

O teste dedicado será executado pelo CI deste PR; nenhum resultado é
antecipado nesta evidência. Sem clone, shell, instalação, execução local,
conta, credencial, segredo, custo, dado pessoal, A2 ou alteração
administrativa. ROADMAP não foi editado manualmente; status permanece
em andamento até CI verde e revisão independente na HEAD final exata.
Produtor não mescla o próprio PR.