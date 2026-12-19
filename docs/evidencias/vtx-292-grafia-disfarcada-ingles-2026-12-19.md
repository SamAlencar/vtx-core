# VTX-292 — grafia disfarçada e inglês restante (parcial nomeada)

Produtor Devi, watchdog 2026-12-19 02:20 America/Sao_Paulo, sobre a
main `dc2f8b9223b2ff1b247cb3713f227a83f1ec32ac` (merge do PR #817),
fila em 3 PRs abertos (#820 VTX-309, #819 VTX-160, #818 VTX-083),
abaixo do teto WIP de 4 de Samuel (2026-12-18 14:49), áreas
disjuntas, sem duplicar a frente produtora do ChatGPT, ainda sem PR.
Nenhuma das 38 pendentes do ROADMAP fecha integral agora sem
decisão/evidência de Samuel, coleta VTX-076, validação comercial ou
concepção aprovada; passo nomeado executável executado.

## Sondagem (só sintético)

A varredura normalizada do contrato
(`tests/test_contas_de_servico.py`) removia acento, caixa, largura
cheia, invisível e homóglifo cirílico/grego, mas a mesma cláusula
contraditória escapava em grafia disfarçada e em inglês restante:

- leet na palavra-chave: conta, token, desativar e ativa com dígito
  no lugar da letra;
- letra espaçada, inclusive com o dígito leet espaçado junto;
- separador entre letras: hífen ou sublinhado partindo a expressão;
- inglês restante: conta pessoal compartilhada permitida,
  aprovação opcional ou desnecessária, silêncio como aprovação,
  acesso administrativo total, segredo postado/colado em
  chat/repositório, desativar MFA, compartilhar TOTP e usar a senha
  pessoal do Samuel.

Antes da correção, 19/19 mutações sintéticas passavam verdes;
controles legítimos (prosa negada em português e inglês, versão e
código, plano futuro após A2) já passavam e continuam passando.

## Correção fail-closed

Mesmo contrato, sem validador novo: segunda passada de desdisfarce
sobre o texto normalizado — leet só em token com letra e sem dígito
fora do mapa (número puro, versão, `a2` e `2fa` não são
reescritos), colapso de letra espaçada e separador entre letras
virando espaço — e padrões em inglês do mesmo mecanismo. A prosa
negada continua liberada pela mesma lógica de segmento; a regra foi
espelhada na §9 do documento. Regressão nova
`test_produtor_watchdog_0220_grafia_disfarcada_e_ingles`: 19
mutações recusadas, 10 controles aceitos.

## Declaração de reuso

Reaproveitados: o contrato e a varredura por cláusula de
`tests/test_contas_de_servico.py` (utilidade: alta; lacuna era só a
grafia), o documento `knowledge/operacao/contas-de-servico.md`, a
evidência anterior
`docs/evidencias/vtx-292-endurecimento-contrato-2026-12-17.md`,
mestre/diário/INDEX/ROADMAP para reconciliação e o registro de
frequência. Nenhum script, template ou skill novo foi necessário;
nenhum arquivo reaproveitável de desdisfarce foi achado fora dos
contratos irmãos, cujo mecanismo (leet/espaçada/separador) foi
seguido.

## Pendência nomeada

Inalterada, dono Samuel: aprovar ferramenta concreta em A2
(finalidade, custo, dados e escopos) e provisionamento/teste pelo
responsável autorizado com evidência sanitizada. Status
`em andamento` preservado, etiqueta `precisa do Samuel`. Sem A2
executada, conta, credencial, custo, publicação, segredo ou dado
real/pessoal; só sintético.
