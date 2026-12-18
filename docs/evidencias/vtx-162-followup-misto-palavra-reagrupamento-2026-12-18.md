# VTX-162 — mistura espaçada, palavras e reagrupamento (18/12/2026)

## Base e escopo

- Repositório: SamAlencar/vtx-core.
- Main reconfirmada antes da produção (merge do PR #780):
  29a4b981bab19f9d48f86b37564389b77802c99f.
- PR #774 mesclado; nenhum PR aberto da VTX-162 encontrado antes da produção.
- Produtor pela rota exclusiva do conector GitHub, sem clone. Só valores sintéticos; nenhuma captura, dado real/pessoal, A2, custo, publicação, segredo ou mudança administrativa.

## Lacunas do mesmo mecanismo e correção

1. **Mistura espaçada com um único separador não-x em IP.** A variante é ambígua com faixa de dimensões. O validador só recusa a forma quando há contexto explícito de rede/host (por exemplo, servidor, gateway ou IP), preservando faixa de dimensões sem esse contexto.
2. **Palavra ou duas letras entre grupos.** O mesmo separador passa a reconhecer tokens alfabéticos repetidos entre grupos, como unidade/palavra usada para disfarçar a fronteira.
3. **Reagrupamento não canônico.** A varredura identifica candidatos com 11 ou 14 dígitos em dois ou mais grupos e recusa partições diferentes dos comprimentos canônicos de CPF/CNPJ.

Tudo foi adicionado ao mesmo scripts/validar_dataset_fine_tuning.py, sem validador paralelo. Regressões sintéticas adicionadas ao teste contratual existente. Controles de não regressão preservam faixa de dimensões, dimensão com x, lista, medida e trecho comum.

## Verificação

A rota GitHub-only não executa ruff, py_compile ou a suíte local. Portanto, nenhum resultado local é alegado. A branch deve passar lint, suíte integral, qualidade e paridade do ROADMAP no CI; o revisor independente deve conferir a HEAD final exata e corrigir qualquer CI vermelho antes de emitir veredito. ROADMAP não foi editado manualmente porque status, título e entregável permanecem inalterados.

## Declaração de reuso

Reutilizados: validador existente, teste contratual existente, contrato de dataset §4, evidência do PR #774, esquema de frequência, mestre e diário. Nenhuma skill, knowledge, script ou template adicional necessário; não foi encontrada lacuna de reuso além das três variantes sintéticas tratadas. Sem novo validador, sem dados de teste reais.

## Parcial nomeada e pendências

VTX-162 continua **não concluída**, status aguardando. Pendências inalteradas com donos: Samuel (lançamento, validação comercial até 3 clientes pagantes, decisão de ativar captura e provedor/custo); advogado + VTX-160 e encarregado VTX-083 (consentimento final/governança); produto (captura somente após opt-in, anonimizador na origem, vínculo fora do dataset, opt-out, expurgo e acesso restrito); qualidade/VTX-163 (lote real validado e evals). Nada disso foi executado.

O produtor não revisa nem mescla o próprio PR. Revisor independente deve sincronizar em união sem reversão se a main avançar, aguardar CI integral verde na HEAD final exata, registrar correções e veredito citando essa HEAD e mesclar sem auto-merge/bypass.

## Correção do revisor corretor independente (rodada das 09:05)

Sondagem limitada de variantes do mesmo mecanismo, só com sintético,
reproduziu escapes e sobre-bloqueios na HEAD do produtor e fechou no
mesmo validador: palavra com pontuação em volta, hífen/sublinhado ou
outro alfabeto entre grupos; palavra repetida em cartão/telefone;
palavra qualquer em IP; mistura espaçada com um separador não-x
decidida por octetos válidos e ausência de unidade depois do último
grupo, sem depender de palavra de contexto; reagrupamento com grupo
de qualquer tamanho, muitos grupos, vírgula/ponto e vírgula colados
e letra solta colada na borda. Sobre-bloqueios corrigidos sem
afrouxar: dimensão com x em todos os separadores, faixa de
dimensões, lista com vírgula espaçada, decimal com uma vírgula e
data/hora. CI vermelho do produtor corrigido (linha em branco dupla
no contrato) e sincronização em união sem reversão sobre a main
pós-#778, preservando os arquivos desse PR. Regressões sintéticas
novas no teste contratual; declaração de reuso acima vale também
para esta correção (mesmo validador, teste, contrato, mestre, diário
e frequência; pacote local retido do produtor subagente conferido
nas variantes, sem duplicar PR).

## Continuidade da revisão (rodada das 09:50)

Revisor anterior interrompido por timeout após corrigir, sem
veredito/merge. HEAD reconfirmada com CI vermelho só no gate
`qualidade`/`ci-required` (gitleaks cross-branch, 3 falsos
positivos sintéticos de outros PRs) e branch atrás da main
pós-#773. Ressincronização em união sem reversão sobre a main
31f72f4455770d6916d18222c3cd0d959c81523e (merge do PR #773, com
`.gitleaksignore` para os falsos positivos sintéticos),
preservando os arquivos desse PR, mestre só a linha VTX-162,
diário uma entrada `aguardando` e frequência em união com ids
únicos. Sondagem limitada adicional do mesmo mecanismo, só com
sintético (palavra com hífen, palavras distintas por fronteira,
reagrupamento em dois grupos de qualquer tamanho, mistura com
símbolo espaçado, telefone/cartão com palavra), sem escape novo
dentro do escopo nomeado e sem sobrebloqueio novo de
dimensão/faixa/medida/prosa/data/versão; limites pré-existentes
na main (faixa com letra solta a/e, CEP com palavra em fronteira
única ambígua com medida) ficam como follow-up nomeado, fora
deste pacote. Declaração de reuso acima vale também para esta
continuidade.

## Correção do revisor corretor independente (rodada das 11:35)

Sondagem limitada de variantes do mesmo mecanismo, só com
sintético, reproduziu escapes na HEAD despachada e fechou no mesmo
validador: frase de duas ou mais palavras repetida idêntica entre
os grupos de documento, cartão, telefone e IP, e palavra com
vírgula espaçada repetida entre grupos reagrupados. Prosa com
substantivos distintos por fronteira, dimensão com unidade, lista
com vírgula espaçada, medida, data/hora e versão seguem aceitas
(regressão sintética nova no teste contratual). Declaração de
reuso acima vale também para esta correção; frequência do revisor
registrada em união, mestre só a linha VTX-162, diário uma entrada
`aguardando`, ROADMAP fora do diff/paridade no gate qualidade.
Parcial nomeada e pendências inalteradas; só sintético, sem A2,
captura, custo, publicação, segredo ou dado real/pessoal.

## Correção do revisor corretor independente (rodada das 12:05)

Sondagem limitada de variantes do mesmo mecanismo, só com
sintético, reproduziu escapes na HEAD despachada e fechou no mesmo
validador: frase repetida com pontuação interna entre as palavras
(barra, vírgula/ponto e vírgula espaçados, ponto, dois-pontos,
pipe e afins), token alfanumérico repetido entre os grupos e frase
curta numa fronteira só de reagrupamento em dois grupos de
documento, empresa, cartão e telefone. Prosa com substantivos
distintos por fronteira, prosa longa entre dois números, lista com
vírgula, dimensão com unidade, medida, data/hora e versão seguem
aceitas (regressão sintética nova no teste contratual; sondagem
local 32 recusadas/20 legítimas). Declaração de reuso acima vale
também para esta correção; frequência do revisor registrada em
união, mestre só a linha VTX-162, diário uma entrada `aguardando`,
ROADMAP fora do diff/paridade no gate qualidade. Parcial nomeada e
pendências inalteradas; só sintético, sem A2, captura, custo,
publicação, segredo ou dado real/pessoal.

## Correção do revisor corretor independente (rodada das 12:35)

Sondagem limitada de variantes do mesmo mecanismo, só com
sintético, reproduziu escape na HEAD despachada e fechou no mesmo
validador: frase repetida com acento divergente numa fronteira
(`foo bár` numa fronteira e `foo bar` nas demais) em documento,
empresa, cartão e IP; a comparação da frase repetida passa a
ignorar diacríticos. Prosa com substantivos distintos, prosa longa
entre dois números, lista com vírgula, dimensão com unidade,
medida, data/hora e versão seguem aceitas (regressão sintética nova
no teste contratual). Declaração de reuso acima vale também para
esta correção; frequência do revisor registrada em união, mestre só
a linha VTX-162, diário uma entrada `aguardando`, ROADMAP fora do
diff/paridade no gate qualidade. Parcial nomeada e pendências
inalteradas; só sintético, sem A2, captura, custo, publicação,
segredo ou dado real/pessoal.

## Correção do revisor corretor independente (rodada das 13:50)

Redespacho após revisores anteriores interrompidos: HEAD
`e7590edbda8abdcaeba0a29c4850530fdf36956a` sobre a main
`26c864ac4e06f547fd979dd8e13a3c9a73f64303` (atrás 0, CI 22/22
verde, etiqueta `precisa do Samuel`), vereditos anteriores em
HEADs superadas reconciliados sem duplicar. Sondagem limitada de
variantes do mesmo mecanismo, só com sintético (cerca de 40
casos), reproduziu escapes na HEAD despachada e fechou no mesmo
validador: frase repetida com uma fronteira divergente próxima
da maioria repetida — ordem das palavras trocada, plural, letra
dobrada, palavra extra ou ausente e frase colada (`foobar`,
`foo_bar`, largura zero) — em documento, empresa, cartão,
telefone e IP, inclusive em duas fronteiras. Prosa com frases
distintas por fronteira, enumeração alfanumérica com dígito
variando (`lote1`/`lote2`, limite nomeado preservado), lista com
vírgula, dimensão com unidade, medida, data/hora e versão
seguem aceitas (regressão sintética nova no teste contratual).
Declaração de reuso acima vale também para esta correção;
frequência do revisor registrada em união, mestre só a nota da
VTX-162, diário uma entrada `aguardando`, ROADMAP fora do
diff/paridade no gate qualidade. Parcial nomeada e pendências
inalteradas; só sintético, sem A2, captura, custo, publicação,
segredo ou dado real/pessoal.

## Correção do revisor corretor independente (rodada das 14:20, drenagem pós-gitleaks)

HEAD despachada `9d4f70bb990981bfaded084a76a12beac5356d79` sobre
a main `26c864ac4e06f547fd979dd8e13a3c9a73f64303`, vereditos
anteriores em HEADs superadas reconciliados sem duplicar. Com o
conserto do gitleaks cross-branch mesclado no PR #805 (main
`0eee229e115f70b0c467cb17f0114266ceee84a6`), sincronização em
união sem reversão sobre essa main, mantendo os 2 fingerprints
exatos dela no `.gitleaksignore` (a branch não tinha fingerprint
obsoleto sem achado a remover). Sondagem limitada de variantes do
mesmo mecanismo, só com sintético (18 casos), reproduziu escapes
na HEAD despachada e fechou no mesmo validador: frase repetida
com duas fronteiras divergentes de formas distintas, cada uma
próxima da frase de referência (letra dobrada de dois jeitos,
frase colada nas duas fronteiras, palavra extra distinta em cada
uma e frase repartida entre fronteiras) em documento, cartão e
IP. Prosa com frases distintas por fronteira, lista com vírgula
e dimensão com unidade seguem aceitas (regressão sintética nova
`test_followup_787_revisor_duas_fronteiras_divergentes`, testes
follow-up 8/8 locais em árvore simulada, `py_compile` ok, ruff
indisponível local declarado, lint no CI). Declaração de reuso
acima vale também para esta correção; frequência do revisor
registrada em união, mestre só a nota da VTX-162, diário uma
entrada `aguardando`, ROADMAP fora do diff/paridade no gate
qualidade. Parcial nomeada e pendências inalteradas; só
sintético, sem A2, captura, custo, publicação, segredo ou dado
real/pessoal.
