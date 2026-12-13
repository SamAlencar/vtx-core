# Protocolo search-first de repositórios

Antes de escrever do zero, procure o que já existe. Antes de adotar, audite.

## Ordem de busca

1. Template ou módulo da VTX.
2. Catálogo coringa adotado em `knowledge/ferramentas/recursos.yaml`.
3. Documentação oficial da stack.
4. Candidato externo novo.

## Quando buscar e quando não

Busque quando a tarefa repete um problema comum: autenticação, pagamento, formulário, tabela, gráfico, teste, acessibilidade, IFC, diagrama. Não busque para regra de negócio do cliente, código pequeno e óbvio, ou quando o catálogo já tem adotado que resolve.

Timebox: 15 minutos e 2 candidatos em tarefa pequena; 45 minutos e 3 candidatos em tarefa normal. Estourou, registre e siga com o melhor caminho conhecido.

## Eliminação rápida

Fora, sem discussão: sem licença ou licença incompatível; abandonado há mais de um ano sem manutenção; instalação por script opaco; telemetria sem desligar; nome parecido com projeto famoso para confundir; pede credencial ampla sem necessidade.

## Pontuação

Adequação 25, segurança 20, manutenção 15, testes 15, documentação 10, licença e custo 10, facilidade de remoção 5. Popularidade é sinal, não prova.

## Licença

Prefira MIT, Apache-2.0 e BSD. Cautela com MPL e LGPL. AGPL, SSPL, BSL ou licença ambígua é A2. Copiar sem licença é proibido. Confira também assets, dados e dependências transitivas.

## Segurança da cadeia

Origem oficial, arquivos de licença e segurança lidos, scripts de instalação revisados, varredura de vulnerabilidade quando houver ferramenta adotada, piloto isolado sem segredo, versão pinada, lockfile, telemetria desligada, menor privilégio. MCP novo nasce somente-leitura.

## Classificação

- A0: uso de recurso adotado e pinado, dentro do uso permitido.
- A1: biblioteca gratuita e reversível, com registro da decisão.
- A2: custo, licença restritiva, dado pessoal, credencial, escrita externa ou padrão para muitos projetos.
- A3: copiar sem licença, expor segredo, executar código opaco.

## Registro

Toda adoção entra no catálogo com licença, pin, uso permitido, riscos, responsável e data de revisão. Decisão curta no plano da tarefa; decisão cara de reverter vira ADR.

## Proibições

Nunca executar instalador opaco sem revisão. Nunca copiar sem licença. Nunca usar versão flutuante em template, skill ou MCP. Nunca esconder dependência nova no meio do diff.

## Simulações de aceitação

Três cenários locais de validação do fluxo estão registrados em [VTX-267 search-first](../../docs/auditorias/vtx-267-simulacoes-search-first.md): biblioteca comum, skill/MCP e candidato sem licença. São simulações documentais; não clonam, instalam ou executam código de terceiros. A suíte `tests/test_busca_repositorios.py` verifica as decisões e a existência/coerência das fontes locais citadas.
