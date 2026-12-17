# VTX-162 — segundo endurecimento do validador do dataset (17/12/2026)

## Entrega

Reverificação do aceite na `main` `4ad37a06` (preparação mesclada no
PR #634 e primeiro endurecimento no PR #656, ambos conferidos pela API;
único PR aberto #668 VTX-305, fora desta área): esquema, consentimento,
anonimização, opt-out, retenção, curadoria/vieses, exemplo sintético e
validador já entregues; dependências VTX-146/VTX-150 concluídas e decisão
A2-2026-002 mantém a VTX-162 aguardando até 3 clientes pagantes. O
restante de ativação segue dono de Samuel/advogado/produto real (abaixo),
mas a sondagem adversarial do validador fail-closed, só com sintéticos,
reproduziu lacunas executáveis sem A2, corrigidas neste pacote. A VTX-162
segue **parcial nomeada (não concluída)**, status `aguardando` no mestre
e uma entrada no diário de 2026-12-17: nenhum registro real foi capturado.

## Lacunas reproduzidas e fechadas

| Lacuna (antes) | Correção |
|---|---|
| CPF/telefone de 11 dígitos e CNPJ de 14 como número JSON em parâmetro passavam | Número integral de 11/14 dígitos recusa (`documento_numerico`); magnitude acima de 10^12 recusa (`numero_excedido`) |
| Chave `api_key`, `password`, `secret`, `credencial`, `whatsapp`, `latitude` passava | Token/substring de segredo e localização na lista de chave proibida, em qualquer nível |
| JWT, `Bearer` curto e chave de acesso colados como valor passavam | Padrões de segredo na varredura de texto, sem ecoar o valor |
| CEP, e-mail espaçado/com `(arroba)`/largura cheia/caractere invisível e CPF/CNPJ com separador misto ou espaçado passavam | Normalização NFKC sem largura zero e padrões de e-mail/documento/CEP ampliados |
| Data `20261217` e de semana ISO `2026-W51-4` passavam; `criado_em` em 2099 passava | Data só canônica `AAAA-MM-DD`, instante ISO com `T`/fuso e criação posterior ao presente (tolerância de 1 dia) recusa |
| Versão de termo/prompt e modelo em texto livre, endpoint como modelo, função `criar_para_cliente…` e `id_registro` com token identificador passavam | Rótulo sem espaço, domínio com caminho não é modelo, nome de função e id sem token identificador |

Contrato automatizado ampliado em
`tests/test_vtx162_dataset_fine_tuning.py` (mutações acima, segredo de
teste montado em runtime, nunca literal, e esta evidência); exemplo
sintético do documento e registro consentido sintético seguem válidos, e
dimensão legítima grande em mm não é recusada.

## Restante nomeado (parcial)

- Samuel: lançamento/validação comercial (adiada até 3 clientes
  pagantes), decisão de ativar a captura e provedor/custo de treino.
- Advogado: consentimento final alinhado à VTX-160; encarregado VTX-083.
- Produto: captura só após opt-in, anonimizador na origem, vínculo
  pessoa ↔ registros fora do dataset, opt-out, expurgo, acesso restrito.
- Qualidade: primeiro lote real validado e modelo aprovado nas evals
  VTX-163 antes de qualquer uso.

## Declaração de reuso

- `knowledge/engenharia/ia/dataset-fine-tuning.md` e as evidências
  anteriores da VTX-162 — contrato e aceite já mesclados, reusados sem
  reescrever; só a varredura (§4) e o validador (§9) ganharam as formas
  novas.
- `scripts/validar_dataset_fine_tuning.py` /
  `tests/test_vtx162_dataset_fine_tuning.py` — validador e contrato
  existentes, endurecidos nos mesmos arquivos, sem validador paralelo.
- `backlog/projeto.yaml` (VTX-162) e `backlog/2026-12-17.yaml` — status
  `aguardando` preservado, uma entrada de diário estendida.
- `registro/frequencia-acesso/README.md` — registro de frequência do
  produtor em `registro/frequencia-acesso/2026-12.jsonl`.
- `knowledge/ROADMAP.md` — status, título e entregável inalterados, sem
  diff esperado; paridade do gerador conferida localmente sobre o
  pacote e de novo no gate qualidade.

## Limites

Endurecimento de validador com sintéticos: não prova anonimização
perfeita de texto livre (revisão humana amostral segue obrigatória), não
ativa captura, não pede consentimento e não treina modelo. Sem A2
executado, custo, publicação, segredo ou dado real/pessoal.
Produtor não mescla nem revisa o próprio PR; revisão independente
confere CI e veredito na HEAD final exata.

## Correção do revisor independente

Sondagem adversarial do revisor sobre a HEAD despachada reproduziu, só
com sintéticos, formas que ainda passavam dentro do mesmo escopo:
rótulo de termo/prompt/modelo e `id_registro` com token identificador
separado ou concatenado, domínio sem caminho como modelo, chave de
segredo concatenada (`minhasenha`, `tokenapi`), e-mail com as palavras
`arroba`/`ponto`, CPF/CNPJ com `_` ou `/`, telefone fixo sem parênteses,
CEP com espaço, domínio com caminho/`ftp://`, `Bearer:`/`Basic`, chave
`ghp_…` montada em runtime nos testes, documento como número com fração
e magnitude igual a 10^12. Correções fail-closed no mesmo validador,
documento §4 e testes de contrato; exemplo sintético e modelo
`modelo-x/v2.1` seguem válidos. Parcial nomeada e donos do restante
inalterados; sem A2, custo, publicação, segredo ou dado real/pessoal.
