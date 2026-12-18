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

## Revisão corretora (rodada 09:05)

- Sondagem limitada só sintética sobre a HEAD do produtor reproduziu
  escapes do mesmo mecanismo: percent-encoding além de cinco camadas e
  sinal de percentual/e-comercial/dígitos em largura cheia antes da
  decodificação (o NFKD final chegava tarde). Correção no mesmo
  normalizador: teto de oito passadas e NFKD dentro do laço.
- Contrato ampliado para 10 positivos (exatamente um achado cada) e 8
  controles negativos (zero achados), com chave/valor montados em tempo
  de execução; sem sobrebloquear placeholder inclusive em largura
  cheia/profundo, prosa, referência sem valor nem percentual comum.
- CI vermelho da HEAD do produtor corrigido no mesmo PR: `lint-markdown`
  MD012 (linhas em branco consecutivas no relatório) e `qualidade`
  (Gitleaks, 3 falsos positivos sintéticos do commit do produtor já
  identificados com fingerprint exato na união do PR #772, linhas
  1224/1225/1228 do teste; mesma união aplicada aqui sem afrouxar regra,
  fonte atual montando chave/valor em tempo de execução), conferido na
  HEAD final exata. Etiqueta `precisa do Samuel` aplicada
  pelo revisor. Declaração de reuso do revisor: reaproveitados e úteis
  o normalizador, o contrato sintético, esta evidência, relatório,
  mestre/diário, INDEX e esquema de frequência; nenhuma skill, knowledge,
  script ou template novo; lacuna procurada e não achada além da
  generalização acima. Pendências de Samuel inalteradas (B-09, intenção
  dos quatro, credencial de leitura de alertas com 403 como lacuna nunca
  zero, escopo de logs/artefatos); só sintético, sem A2/custo/publicação/
  segredo/dado real ou pessoal/mudança administrativa.

## Revisão corretora (rodada 09:50, redespacho)

- HEAD despachada `3ea1f6b2` reconfirmada pela API (CI 22/22 verde,
  0 comentários/reviews, etiqueta `precisa do Samuel`), atrás da
  `main` pós-#773/#783/#782/#792/#784/#786/#772; sincronização em união sem reversão
  (`.gitleaksignore` da `main` já é superconjunto dos fingerprints
  sintéticos, mestre só a nota da VTX-302, diário uma entrada,
  frequência em união (414 registros, ids únicos), ROADMAP fora do diff/paridade no gate
  qualidade, auditor 100755).
- Sondagem limitada só sintética conferiu o pacote local retido do
  produtor subagente e reproduziu escapes na HEAD despachada,
  fechados no mesmo auditor sem duplicar achado: esquema
  `Authorization` com `=`/vírgula/ponto-e-vírgula/pipe entre esquema
  e valor (contagem única), `Digest` com parâmetros separados por
  espaço e parâmetro de assinatura/token direto sem duplicar nome do
  esquema nem parâmetro, chaves de frase privada/de assinatura/
  mestra/de chave, seed de assinatura, valor de HMAC/MAC/seed/frase/
  material, `pass_code`, `pass` de keystore/truststore/carteira/
  cofre/chave/certificado/TLS e chave qualificada TLS/SSL/
  certificado/PEM/DER/carteira, metadado de formato após chave
  qualificada com valor opaco (`private_key_pem`, `api_key_txt`),
  separador símbolo fraco fora das faixas anteriores e símbolo/
  número de apresentação que o NFKD dobra em letra/dígito por
  categoria/dobra sem enumerar glifo exigindo cara de credencial,
  ternário com referência genérica por índice/atributo e ternário
  invertido, e `join` com gerador/`map` sobre literais — sem
  sobrebloquear referência sem literal, prosa, temperatura/
  enumeração, `catch_phrase`, `key_value`/`hash_value` genéricos,
  `public_key_pem`/`verification_key_pem`, caminho com dígito/hífen
  nem referência de host.
- Regressão nova: 52 positivos (exatamente um achado cada) e 16
  controles negativos; suíte do arquivo 43/43 local em árvore
  simulada, `py_compile`/YAML ok, ruff indisponível local declarado
  (lint no CI integral da HEAD final exata).
- Declaração de reuso do revisor: reaproveitados e úteis o auditor,
  o contrato sintético, esta evidência, relatório, mestre/diário,
  INDEX e esquema de frequência; nenhuma skill, knowledge, script ou
  template novo; lacuna procurada e não achada além das variantes
  acima. Pendências de Samuel inalteradas: B-09, intenção individual
  dos quatro repositórios, credencial de leitura para alertas (403
  segue lacuna, nunca zero) e escopo de logs/artefatos. Parcial
  nomeada, `em andamento` preservado; só sintético, sem A2/custo/
  publicação/segredo/dado real ou pessoal/mudança administrativa.
