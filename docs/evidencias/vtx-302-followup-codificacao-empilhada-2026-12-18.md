# VTX-302 — follow-up de codificação empilhada (2026-12-18)

## Estado e base

- Produtor sobre a `main` confirmada em `29a4b981bab19f9d48f86b37564389b77802c99f`; PR #781 já mesclado e nenhum PR aberto da VTX-302 encontrado antes de criar esta branch.
- VTX-302 permanece `em andamento`, parcial nomeada. Nenhuma pendência de Samuel foi alterada.
- Somente marcadores sintéticos criados no teste; nenhuma amostra real, credencial, dado pessoal ou conteúdo de cliente foi consultado.

## Variante reproduzida e correção

Uma única passada de decodificação permitia que a mesma atribuição sensível fosse escondida por camadas sucessivas de codificação, por exemplo percent-encoding duplo/triplo, entidades HTML aninhadas e escape JSON que revela outro escape na passada seguinte.

O mesmo normalizador `_normalizar` agora repete, no máximo cinco vezes e até estabilizar, as decodificações já existentes de CDATA, entidades HTML, percent-encoding ASCII e escapes `\\uXXXX`/`\\xXX`. A normalização continua apenas para detecção; nenhum texto decodificado é ecoado. O limite fixo impede loop ilimitado. Não foram adicionados novos padrões de credencial, exceções, ignores ou supressões de Gitleaks.

## Regressões sintéticas

- 6 variantes positivas: percent-encoding em duas/três camadas, entidades HTML em duas/três camadas, escape JSON que revela outro escape e combinação de percent-encoding com entidade HTML.
- 5 controles negativos: variável de host, placeholder instrucional, prosa descritiva, referência a variável de ambiente sem valor literal e atribuição vazia.
- Os positivos exigem exatamente um achado; os negativos exigem zero padrões sensíveis. Todos os valores são fictícios e declarados diretamente no teste.
- O arquivo de contrato passa a ter 41 testes esperados (39 existentes + 2 novos). Execução local não realizada: restrição expressa de operar só pelo conector GitHub, sem clone. A execução real e lint ficam condicionados ao CI integral da HEAD final exata; não se declara teste verde antes do resultado.

## Reconciliação, reuso e limites

- Mestre e diário preservam VTX-302 como `em andamento`, uma entrada cada; as quatro pendências seguem com Samuel: B-09, intenção individual dos quatro repositórios não referenciados, credencial de leitura para alertas e definição do escopo de logs/artefatos.
- ROADMAP não foi editado: status, título e entregável permanecem inalterados; a paridade deve ser verificada pelo gate oficial de qualidade no CI. Nenhuma regeneração manual ou alternativa foi usada.
- Reuso declarado: reaproveitados e úteis o normalizador existente, o arquivo de testes sintéticos, o relatório, a evidência anterior, mestre/diário, INDEX e esquema do registro de frequência. Nenhuma skill, knowledge, script ou template novo foi criado; não foi identificada lacuna que exigisse artefato novo além da generalização limitada do normalizador.
- Registro de frequência do produtor acrescentado em união, com identificador próprio; ROADMAP apenas consultado.
- Sem A2, custo, publicação, alteração de visibilidade/permissão/configuração administrativa, segredo, dado real/pessoal ou execução contra repositório externo. Produtor não revisa nem mescla o próprio PR.
