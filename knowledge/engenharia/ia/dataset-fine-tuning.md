# Dataset de fine-tuning futuro: pedido → ação no IFC (VTX-162)

> **Estado: preparação completa, captura NÃO ativada.** Este documento é o
> pacote executável de preparação da VTX-162 (F13, IA aplicada): esquema do
> registro pedido → ação no IFC, regra de consentimento explícito,
> anonimização, opção de sair (opt-out), retenção e exclusão, qualidade,
> curadoria e vieses, exemplo sintético validável e validador fail-closed.
> Nenhum dado real foi capturado, nenhum consentimento foi pedido e nenhum
> fine-tuning foi feito. A captura real e o treino dependem do lançamento e
> de decisão do Samuel; até lá a VTX-162 segue `aguardando` no backlog,
> adiada até 3 clientes pagantes, como registrado no mestre.

## 1. Objetivo e fronteiras

Quando a plataforma estiver em uso real, cada pedido do projetista e a ação
resultante no modelo IFC formam um par de treino valioso: ensina o modelo a
traduzir pedido em português para a função de domínio certa, com parâmetros
certos, no contexto certo. Capturar isso sem regra vira passivo: dado de
cliente usado para treino sem consentimento, identificador pessoal vazando
para o dataset e viés silencioso. Esta preparação fixa a regra antes de
existir o primeiro registro real.

Fronteiras com o que já existe:

- [Privacidade em IA](../../conformidade/ia-privacidade.md) (VTX-150) trata
  do provedor: retenção zero e não treino nos prompts enviados. Este
  documento trata do dataset **próprio** da VTX: mesmo com provedor que não
  treina, guardar o par pedido → ação para treinar depois exige
  consentimento próprio e específico.
- [Funções de domínio para tool-calling](funcoes-de-dominio.md) (VTX-146)
  define a ação: função nomeada, versão do esquema e parâmetros JSON. O
  registro guarda exatamente isso, nunca script livre sem revisão.
- [Evals de modelagem IFC](evals.md) (VTX-163) mede regressão ao trocar
  modelo ou prompt. Dataset novo ou modelo fine-tuned só entra depois de
  passar na suíte de evals; treino não é evidência de qualidade.
- [Programa alpha](../../processos/programa-alpha.md) (VTX-161) não autoriza
  captura para treino: participar do alpha e consentir com fine-tuning são
  consentimentos separados, e o segundo nunca é condição do primeiro.
- Termos e política de privacidade são da VTX-160 (minutas preliminares,
  revisão por advogado pendente). Nada aqui é parecer jurídico nem texto
  vigente para o usuário; a redação final do consentimento nasce lá, com
  aprovação do Samuel.

Fora desta preparação: escolher provedor ou modelo de treino, custo de
treino, captura em produção, contato com cliente e qualquer promessa
comercial. Só ferramentas grátis/open-source no desenho, como pede o
mestre; treino pago seria decisão nova do Samuel.

## 2. Esquema do registro (versão 1)

Um registro é um par pedido → ação com contexto, resultado e metadados
mínimos. Campo fora do esquema recusa o registro inteiro (fail-closed):
dataset de treino não aceita campo "só desta vez", porque é assim que
identificador pessoal entra.

| Campo | Conteúdo | Regra |
|---|---|---|
| `versao_esquema` | `1` | Versão desconhecida recusa |
| `id_registro` | Identificador opaco | Sem nome, e-mail ou projeto; sintético começa com `sintetico-` |
| `origem` | `sintetico` ou `consentido` | Sem terceira origem |
| `pedido.texto` | Pedido já anonimizado, pt-BR | 1 a 2.000 caracteres, sem identificador detectável |
| `pedido.idioma` | `pt-BR` | Outro idioma é versão nova do esquema |
| `pedido.canal` | `chat`, `api` ou `sintetico` | Sintético só com canal `sintetico` |
| `contexto_ifc.esquema_ifc` | `IFC2X3`, `IFC4` ou `IFC4X3` | Enum fechado |
| `contexto_ifc.disciplina` | Disciplina do pedido | Enum fechado, usado no balanceamento |
| `contexto_ifc.unidades` | `mm` | Unidade única evita ambiguidade de parâmetro |
| `contexto_ifc.elementos[]` | Tipo IFC, `ref_anonima` (`elem-0001`) e propriedades mínimas | GlobalId real nunca entra; referência é pseudônimo local do registro |
| `acao.tipo` | `funcao_dominio` ou `correcao_humana` | Script livre não é ação de treino |
| `acao.funcao` | Nome da função de domínio | Mesmo nome do catálogo da VTX-146 |
| `acao.versao_esquema_funcao` | Semver da função | Parâmetro só faz sentido com a versão |
| `acao.parametros` | Parâmetros JSON rasos | Chave identificadora proibida em qualquer nível |
| `resultado.estado` | `aceito`, `corrigido`, `rejeitado` ou `erro` | Quem decide é o projetista, não o modelo |
| `resultado.validacao_ifc` | `aprovado`, `reprovado` ou `nao_executado` | Validação do IFC resultante |
| `resultado.correcao` | O que o humano corrigiu | Obrigatória se `corrigido`, proibida nos demais |
| `consentimento` | Estado, versão do termo, data, escopo e opt-out | Seção 3 |
| `anonimizacao` | Aplicada, método e data de verificação | Seção 4; sem aplicar, não entra |
| `metadados.criado_em` | Instante de criação | ISO 8601 com hora e fuso explícitos; data solta recusa |
| `metadados.modelo` | Nome/versão do modelo que agiu, ou `null` | Nunca chave, conta ou endpoint com credencial |
| `metadados.versao_prompt` | Versão do prompt | Reproduzibilidade do par |
| `metadados.retencao_ate` | Data limite de retenção | Teto de 24 meses, seção 6 |
| `metadados.qualidade` | Revisão humana e rótulo `ouro`, `prata` ou `descartar` | Seção 7 |

Metadado mínimo é regra, não economia: o que o treino não precisa (quem
pediu, qual projeto, qual empresa, quando exatamente no relógio do cliente)
não é guardado. `criado_em` existe para retenção e ordenação de versões,
não para perfilar uso.

## 3. Consentimento explícito

- **Opt-in separado e específico.** Consentir com o uso da plataforma, com
  o alpha ou com os termos gerais não autoriza fine-tuning. A captura só
  começa para quem marcar, de forma livre e destacada, o consentimento de
  uso dos pares pedido → ação para treino e avaliação de modelos.
- **Sem consentimento presumido.** Silêncio, aceite antigo, conta paga ou
  "já usava antes da regra" não contam. Registro de origem `consentido`
  sem estado `concedido`, versão do termo e data é recusado pelo validador.
- **Escopo declarado.** O consentimento cobre `fine_tuning` e, se marcado,
  `avaliacao`. Uso fora do escopo (publicidade, venda de dado, treino de
  terceiro) está proibido mesmo com consentimento de treino.
- **Quem consente.** O titular do dado e quem tem direito sobre o projeto.
  Projetista não consente por dado sigiloso de contratante sem autorização
  dele; na dúvida, não captura.
- **Registro do consentimento.** Versão do termo aceita e data ficam no
  registro; o vínculo com a pessoa fica fora do dataset, no sistema de
  contas, para o opt-out conseguir encontrar e apagar os registros dela
  sem o dataset precisar saber quem ela é.
- **Mudança de finalidade.** Finalidade nova exige consentimento novo.
  Termo novo não revalida registro antigo para uso que o termo antigo não
  cobria.

## 4. Anonimização

Anonimização acontece **antes** de o registro existir, na captura, e é
verificada de novo na curadoria. Método `remocao_e_pseudonimizacao_v1`:

1. **Remover** nome de pessoa, empresa, projeto, endereço, e-mail, telefone,
   CPF/CNPJ, URL e qualquer identificador direto do pedido, da correção e
   das propriedades. Placeholder genérico quando a frase precisa do lugar:
   `[NOME]`, `[PROJETO]`.
2. **Pseudonimizar** referências do modelo: GlobalId e nome de elemento
   viram `ref_anonima` local (`elem-0001`), válida só dentro do registro.
   Nome de parede, pavimento ou ambiente que identifique o empreendimento
   sai ou vira genérico ("pavimento tipo").
3. **Minimizar o contexto.** Só os elementos e propriedades que a ação usa.
   Modelo IFC inteiro, arquivo original e histórico de conversa não entram
   no dataset.
4. **Varredura automática.** O validador recusa padrão de e-mail (também
   espaçado, com `(arroba)`, `[at]`/`(at)`, `[.]`/`(dot)` ou a palavra
   `arroba`/`ponto`, largura cheia ou caractere invisível/de formato no
   meio), CPF/CNPJ com separador misto, repetido sem teto (4+ também),
   qualquer pontuação ou símbolo entre os grupos (sequência sem
   letra nem dígito), colchetes ou ditado (nome de símbolo como
   `ponto`/`traço`/`barra`/`vírgula`/`asterisco`/`cerquilha`, em
   maiúsculas ou com pontuação em volta, ou o `x` entre grupos), ou
   uma letra solta qualquer entre os grupos (`123a456a789a00`, caixa,
   acento ou outro alfabeto, com espaço ou pontuação em volta — o
   mesmo vale para CNPJ, cartão, telefone e CEP, e para IP e par de
   coordenadas com letra distinta do `x` de dimensão, que continua
   legítimo em `100x200x300x400 mm` — mistura colada de `x` com
   outra letra ou símbolo entre os grupos (`192x168a10a25`,
   `-22x123456 -47a123456`) também recusa, assim como a mistura
   espaçada de `x` com outra letra ou símbolo em IP com ao menos
   dois separadores que não são `x` (`192 x 168 a 10 a 25`,
   `192.168 x 10.25`) e ponto/vírgula colados na letra solta em
   CEP, cartão e telefone (`01310.a100`, `4111,a1111...`) — a
   exclusão de ponto/vírgula vale só para separador sem letra, que
   preserva medida e lista —, sem sobrebloquear lista/faixa de
   dimensões (`100 x 200 a 300 x 400 mm` tem um só separador que
   não é `x`); palavra inteira ou duas letras
   entre grupos não vira separador, para unidade e prosa legítimas
   como `mm`, `de` e `por` não sobrebloquearem; letra solta colada
   na borda do agrupamento (`a123a456a789a00`, `12345678900a`),
   glifo único que a normalização expande para várias letras entre
   grupos e par de coordenadas com `x` nos dois separadores
   internos (`-22x123456 -47x123456`) também recusam), ou
   sem formato — inclusive como número
   JSON, sem formato de texto —, telefone com ou sem parênteses, com
   ponto, grupo do 9 ou separador repetido/alternativo sem teto, CEP
   com separador repetido ou alternativo (sem ponto nem vírgula:
   `12345.678 mm` e `01310,100 mm` são medidas legítimas), URL com ou
   sem esquema (`www.`), domínio nu, IP, par de coordenadas e cartão
   agrupado, todos também com separador repetido ou qualquer
   símbolo sem letra nem dígito (`*`, `|`, `#`, `@`, `§`, `%`, `=`,
   `+`, `~`, euro, estrela, bullet e afins; CEP sem ponto nem
   vírgula, demais sem vírgula de lista/medida) sem teto entre
   grupos, GlobalId IFC de 22 caracteres, segredo
   colado (JWT, `Bearer` com ou sem espaço após os dois-pontos, chave de
   acesso com prefixo de provedor, cabeçalho de chave privada, senha
   atribuída) e chave com
   token ou forma concatenada de identificador ou segredo
   (`nome_do_cliente`, `globalid`, `nomecliente`, `cliente`, `global_id`,
   `token`, `api_key`, `password`, `secret`, `credencial`, `whatsapp`,
   `latitude`, `passaporte`, `cnh`, `data_nascimento`, `contato`, `pix`,
   `cartao`, `obra`, `projeto`, `cidade` etc.; `tipo_projeto`/`tipo_obra`
   genéricos continuam válidos) em qualquer nível de parâmetros e
   propriedades, além
   de identificador em versão de termo/prompt, modelo, nome de função e
   `id_registro`, inclusive token concatenado (`registrocliente`,
   `minhasenha`). Versão de termo/prompt e modelo são rótulos sem espaço
   nem token identificador, não texto livre, e domínio/endpoint não é
   nome de modelo. Erro devolve caminho
   e código, nunca o valor recusado — nem nome de campo fora do esquema
   que possa ser o próprio identificador.
5. **Revisão humana amostral.** Texto livre pode identificar sem padrão
   ("a casa da esquina da rua X"). Amostra de registros novos passa por
   revisão humana antes de virar `ouro`; achado de identificador apaga o
   registro e vira caso de teste do anonimizador.

Anonimizado não é sinônimo de irreversível para sempre: pedido muito
específico pode ser reconhecível por quem conhece o projeto. Por isso o
dataset fica em acesso restrito, fora de repositório público, e o opt-out
da seção 5 continua valendo mesmo depois da anonimização.

### Follow-up sintético — mistura espaçada, palavras e reagrupamento

O endurecimento posterior ao PR #774 mantém o mesmo validador e fecha
três grafias ainda não cobertas: (1) IP com mistura espaçada de x e
um único separador diferente de x, ou palavra qualquer entre os
grupos, recusado quando os quatro octetos são válidos e não há
unidade depois do último grupo (faixa/lista de dimensões como
100 x 200 a 300 x 400 mm segue aceita); (2) palavras ou sequências
de duas ou mais letras repetidas entre grupos numéricos de
documento, cartão e telefone, com pontuação em volta inclusive,
que não anonimizam um identificador; e (3) CPF/CNPJ reagrupados
em comprimentos de grupo não canônicos de qualquer tamanho,
conferidos pela soma de 11 ou 14 dígitos, sem depender de uma
partição fixa. Os testes usam exclusivamente valores sintéticos
e preservam dimensões, faixa, listas, medidas, data/hora, versão,
prosa e trechos comuns. Frase de duas ou mais palavras repetida
idêntica entre os grupos, e palavra com vírgula espaçada repetida,
também são separador disfarçado; prosa com substantivos distintos
por fronteira segue aceita. O mesmo vale para frase repetida com
pontuação interna entre as palavras, token alfanumérico repetido
entre os grupos e frase curta numa fronteira só de reagrupamento
em dois grupos e frase com acento divergente numa fronteira
(a comparação ignora diacríticos); prosa longa entre dois números
e lista com vírgula seguem aceitas. Frase repetida com
fronteiras divergentes próximas da frase de referência (ordem
trocada, plural, letra dobrada, palavra extra ou ausente, frase
colada, inclusive duas divergentes de formas distintas) também é
separador disfarçado; prosa com frases distintas por
fronteira e enumeração alfanumérica com dígito variando seguem
aceitas.

Domínio nu também recusa com TLD genérico, setorial ou de país fora
da lista estreita original (xyz, store, cloud, blog, me, tv, cc,
us, uk e afins), subdomínio, caixa alta, punycode, nome interno e
separador ofuscado com colchetes/parênteses ou ponto espaçado
(inclusive espaço só antes do ponto, ponto repetido espaçado, TLD
entre colchetes colados e ponto+espaço com TLD que não é palavra);
enumerar TLD não fecha a classe, então com separador de ponto,
símbolo que não é prosa nem atribuição ou colchete colado o rótulo
final genérico com duas ou mais letras recusa sem depender da
lista (inclusive leet, acento/homóglifo e letra separada no TLD);
separador misto colado que não é prosa (ponto+hífen/underline,
`_-`, `-_`, ponto+símbolo, símbolo+ponto, ponto+colchete) e TLD
soletrado letra a letra com separador colado ou ponto espaçado
(c.o.m, c/o/m, `[c][o][m]`), separador misto com ponto/símbolo
dos dois lados (.-., .-_, |.|, ~.~), misto colado em colchete
(.-[rótulo], |.[rótulo], espaço antes do ponto+colchete, ponto
espaçado+colchete), colchete envolvendo ponto+rótulo
((.rótulo), .[.rótulo], aninhado), colchete duplo após ponto, TLD soletrado após
ponto+espaço (. c o m), ponto+símbolo/símbolo+ponto colados com
símbolo que não é prosa (.=, =., .+, +., .!, !., .?, ?., .$,
$., .%, %., .&, &.), colchete colado com espaço interno
([ rótulo ], .[ rótulo ]) e símbolo não-prosa colado em
colchete (|[rótulo], /[rótulo], ~[rótulo], ^[rótulo]), colchete
de abertura colado sem fechamento, colchete duplo, sufixo
colado após o fechamento e ditado dentro do colchete
([dot rótulo]) também recusam;
extensão de arquivo do
fluxo (ifc, rvt, py, md, json, zip, mov, dwg, dxf, pdf, csv, png,
xlsx, skp, blend, js, ts, css, html, xml, yaml, tar, gz, docx,
java, map e afins), versão, dimensão, medida, abreviatura com
ponto+espaço e de uma letra (e.g., i.e.), seção a.b.c, frase
seguinte, barra/hífen/underline de prosa, placeholder, atribuição
e prosa com "ponto com" seguem aceitos, e o domínio ditado sem
colchetes, barra/hífen/underline/ponto+espaço com TLD palavra,
símbolo único/duplo de prosa, atribuição ou código com TLD
palavra, barra/vírgula/ponto e vírgula/dois-pontos com ponto,
ponto+espaço+colchete simples (. (rótulo), nota de
rodapé), pontuação soletrada, rótulo final começando com dígito
e pontuação de frase, ambíguos com prosa/código, ficam para a
revisão humana amostral acima.

## 5. Opção de sair (opt-out) e revogação

- Sair é tão fácil quanto entrar: mesmo canal do consentimento, sem
  justificativa, sem perda de função da plataforma e sem contato de
  retenção. `opt_out_disponivel` falso recusa o registro no validador.
- Ao revogar, os registros da pessoa são **apagados do dataset** e de
  qualquer fila de treino, e a captura dela para na hora. Estado
  `revogado` ou `ausente` nunca entra em lote de treino.
- Limite honesto, declarado no termo: modelo já treinado não "desaprende"
  um registro sob demanda. A revogação garante exclusão do dataset e de
  todos os treinos seguintes; se um modelo em produção tiver treinado com
  o registro, ele entra na fila de retreino sem o dado na próxima versão,
  e isso é dito ao titular sem promessa de apagamento retroativo do peso.
- O pedido de saída gera registro de exclusão sem conteúdo: data, escopo e
  quantidade de registros apagados. Nunca o texto apagado.

## 6. Retenção e exclusão

- **Teto de 24 meses** por registro (`retencao_ate`), ou até a revogação,
  o que vier antes. Vencido o prazo, apaga; renovar retenção exige
  finalidade e consentimento vigentes, não inércia.
- **Dado bruto não é retido.** Pedido original, arquivo IFC e conversa
  seguem a retenção do produto; o dataset guarda só o registro já
  anonimizado. Não existe "guardar o bruto para anonimizar depois".
- **Backup segue a mesma regra.** Exclusão alcança réplicas e backups no
  ciclo de rotação declarado; backup não é arquivo morto de dataset.
- **Exclusão verificável.** Rotina de expurgo lista ids vencidos/revogados,
  apaga e registra quantidade e data. Registro vencido em lote de treino é
  falha de curadoria, não detalhe.
- **Incidente.** Vazamento do dataset é incidente de dado pessoal até prova
  contrária, porque texto livre anonimizado pode reidentificar. Resposta
  segue o papel de encarregado (VTX-083) e a política da VTX-150.

## 7. Qualidade, curadoria e vieses

- **Rótulo pela evidência.** `ouro`: resultado aceito ou corrigido pelo
  projetista, validação IFC aprovada e revisão humana. `prata`: aceito sem
  revisão humana completa. `descartar`: rejeitado, erro, duplicado ou
  suspeito de identificador. Rejeitado nunca vira exemplo positivo; pode
  virar caso de eval, com o mesmo consentimento.
- **Correção humana vale mais que aceite.** Par corrigido ensina o erro e o
  conserto; por isso `correcao` é obrigatória e entra na curadoria com
  prioridade, sem expor quem corrigiu.
- **Deduplicação.** Pedidos repetidos do mesmo usuário/projeto não pesam
  mais: deduplica por pedido normalizado + função + parâmetros, mantendo o
  de melhor rótulo.
- **Separação treino/validação sem vazamento.** A divisão é por projeto
  pseudonimizado fora do dataset, nunca aleatória por registro: o mesmo
  projeto nos dois lados infla a métrica e esconde regressão. A suíte da
  VTX-163 continua sendo a régua de troca de modelo.
- **Vieses conhecidos e mitigação.** Quem consente não é amostra neutra
  (alpha e clientes grandes sobrerrepresentados); disciplina com mais uso
  domina; pedido bem escrito é mais fácil de aceitar e vira `ouro` com mais
  frequência. Curadoria mede a distribuição por disciplina, função e
  estado do resultado a cada lote, balanceia por teto por função/disciplina
  e registra a distribuição no lote. Ausência de uma disciplina é declarada
  como limite do modelo, não maquiada com sintético sem rótulo: sintético
  entra marcado `origem: sintetico` e nunca conta como uso real.
- **Norma não nasce do dataset.** Frequência de pedido não vira regra
  técnica: o projetista revisa e assina o projeto, e parâmetro frequente
  mas errado continua errado. Curadoria descarta par que ensine atalho
  contra a função de domínio versionada.

## 8. Exemplo sintético validável

Registro fictício, sem titular, no esquema versão 1. O teste de contrato
extrai este bloco e valida com o validador; mutações sem consentimento, com
identificador pessoal e fora do esquema são recusadas.

```json
{
  "versao_esquema": 1,
  "id_registro": "sintetico-0001",
  "origem": "sintetico",
  "pedido": {
    "texto": "Criar parede externa de 5 metros com 15 cm de espessura e 2,8 metros de altura no pavimento tipo.",
    "idioma": "pt-BR",
    "canal": "sintetico"
  },
  "contexto_ifc": {
    "esquema_ifc": "IFC4",
    "disciplina": "arquitetura",
    "unidades": "mm",
    "elementos": [
      {
        "tipo": "IfcBuildingStorey",
        "ref_anonima": "elem-0001",
        "propriedades": {"uso": "pavimento_tipo"}
      }
    ]
  },
  "acao": {
    "tipo": "funcao_dominio",
    "funcao": "criar_parede",
    "versao_esquema_funcao": "1.0.0",
    "parametros": {
      "comprimento_mm": 5000,
      "espessura_mm": 150,
      "altura_mm": 2800,
      "externa": true
    }
  },
  "resultado": {
    "estado": "aceito",
    "validacao_ifc": "aprovado",
    "correcao": null
  },
  "consentimento": {
    "estado": "sintetico_sem_titular",
    "versao_termo": null,
    "registrado_em": null,
    "escopo": ["fine_tuning", "avaliacao"],
    "opt_out_disponivel": true
  },
  "anonimizacao": {
    "aplicada": true,
    "metodo": "remocao_e_pseudonimizacao_v1",
    "verificado_em": "2026-12-17"
  },
  "metadados": {
    "criado_em": "2026-12-17T00:00:00-03:00",
    "modelo": null,
    "versao_prompt": "sintetico-v1",
    "retencao_ate": "2028-12-16",
    "qualidade": {"revisado_por_humano": true, "rotulo": "ouro"}
  }
}
```

## 9. Validador fail-closed

[`scripts/validar_dataset_fine_tuning.py`](../../../scripts/validar_dataset_fine_tuning.py)
implementa o contrato: esquema exato em todos os níveis, enums fechados,
consentimento vigente ou sintético sem titular, opt-out obrigatório,
anonimização aplicada, varredura de identificador pessoal em texto e em
chave, retenção dentro do teto e coerência de rótulo. Endurecimento de
2026-12-17 (parcial nomeada, captura segue não ativada): tipo fora do
esquema recusa com código em vez de exceção, número não finito
(`NaN`/`Infinity`), chave JSON duplicada em qualquer nível e JSON muito
aninhado recusam o arquivo (saída 2), `id_registro` duplicado no lote
recusa, versão do esquema é
inteiro exato, `criado_em` exige hora e fuso, e consentimento/verificação
de anonimização posteriores à criação recusam. Segundo endurecimento de
2026-12-17 (parcial nomeada, captura segue não ativada): identificador
numérico ou ofuscado e segredo colado recusam, data só canônica
`AAAA-MM-DD`, `criado_em` no futuro recusa e rótulo de versão/modelo,
nome de função e `id_registro` não carregam identificador. Uso:

```bash
python scripts/validar_dataset_fine_tuning.py lote.json
```

Saída `0` válido, `1` recusado com caminho e código de cada erro (sem
ecoar valor), `2` arquivo inválido. O validador não captura, não envia e
não treina nada: ele só decide se um registro pode existir no dataset.
Validador verde não prova anonimização perfeita de texto livre; a revisão
humana amostral da seção 4 continua obrigatória.

## 10. Checklist de ativação (portões e donos)

- [ ] Samuel: lançamento/validação comercial (tarefa adiada até 3 clientes
      pagantes; antecipar é decisão registrada dele) e decisão de ativar a
      captura, com finalidade e escopo aprovados.
- [ ] Advogado: redação final do consentimento e da política, alinhada às
      minutas da VTX-160; encarregado de dados designado (VTX-083).
- [ ] Produto: captura ligada só após opt-in, anonimizador na origem,
      vínculo pessoa ↔ registros fora do dataset, opt-out no mesmo canal,
      expurgo por retenção/revogação e acesso restrito ao dataset.
- [ ] Provedor de treino: contrato de não treino/retenção conferido na
      fonte oficial (VTX-150) ou treino local/open-source; custo é decisão
      do Samuel.
- [ ] Qualidade: primeiro lote só com registro validado, distribuição por
      disciplina/função registrada e modelo resultante aprovado na suíte de
      evals da VTX-163 antes de qualquer uso.

Até todos os portões fecharem, o estado correto é o atual: esquema, regra e
validador prontos, zero registro real capturado.
