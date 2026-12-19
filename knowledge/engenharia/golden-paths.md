# Golden paths anotados

Exemplo bom vale mais que regra abstrata. Cada caminho mostra o jeito VTX de resolver, com o porquê ao lado.

## Tarefa nova no backlog

Cartão de partida, pacote de contexto, plano curto, branch, teste, diário, PR. Por quê: contexto pequeno, evidência antes da afirmação, revisão independente.

## Formulário com banco

Validação no cliente e no servidor, tabela com RLS, leitura só por papel de serviço, aviso sem dado pessoal. Por quê: o formulário é porta pública; quem lê é o sistema, não o visitante.

## Biblioteca nova

Search-first, licença conferida, pin, piloto isolado, registro no catálogo. Por quê: dependência é código de terceiro rodando com o nosso nome.

## Correção de bug

Teste que reproduz primeiro, correção mínima, teste verde, nota no diário. Por quê: sem reprodução, a correção é palpite.

## O que não é golden path

Copiar código sem licença, pular teste por pressa, aprovar o próprio trabalho, esconder dependência no diff.

## Exemplo ponta a ponta plug and play

Pedido de referência: "inclua o lote de tarefas e execute". O fluxo abaixo é o
procedimento esperado; a existência desta descrição não comprova, por si só,
que o mesmo percurso foi executado nos dois editores:

1. Humano abre o repositório e pede em linguagem natural.
2. Agente lê instruções e cartão de partida, escolhe papel pelo roteador.
3. Tarefas entram no backlog com aceite e tamanho; ROADMAP regenerado.
4. Execução em PRs temáticos, um por vez, com ruff e suíte antes de cada push.
5. Revisor independente confere CI e diff; correção volta em novo push.
6. Merge só com CI verde e veredito na HEAD exata; diário registra o estado.
7. Aprovações humanas ficam registradas por cartão/ação; não se presume aprovação
   a partir de comentário do autor nem de merge isolado.

### Evidência parcial verificável pela API — VTX-285 (14/12/2026)

A consulta aos metadados REST dos PRs do histórico citado confirma os seguintes
intervalos entre `created_at` e `merged_at` (UTC):

| PR | Escopo resumido | Tempo abertura → merge |
|---|---|---:|
| [#144](https://github.com/SamAlencar/vtx-core/pull/144) | Lote de backlog plug and play | 13m41s |
| [#147](https://github.com/SamAlencar/vtx-core/pull/147) | Partida, roteador e contas | 12m23s |
| [#148](https://github.com/SamAlencar/vtx-core/pull/148) | Segredos e operação | 7m52s |
| [#149](https://github.com/SamAlencar/vtx-core/pull/149) | README, onboarding e cliente | 4m39s |
| [#150](https://github.com/SamAlencar/vtx-core/pull/150) | Doctor, métricas e aprovações | 20m12s |

Esses cinco intervalos somam 58m47s de tempo de ciclo dos PRs; não medem
tempo ativo de edição, espera humana nem esforço. O PR #146 foi fechado sem
merge. O PR #145 registra uma decisão A2 e não foi contado como execução do
caminho. Os cinco PRs mesclados são evidência de entregas fragmentadas no
repositório, mas não demonstram por si só o aceite completo da VTX-285.

A API de reviews retornou zero submissões formais nos cinco PRs consultados.
A API de comentários retornou 11 comentários de revisão: quatro em #144,
dois em #147, um em #148, um em #149 e três em #150. Todos aparecem sob a
conta GitHub `SamAlencar` e todos os cabeçalhos consultados registram
"Veredito: Mudanças necessárias". Portanto, não há base verificável para
contar aprovações independentes a partir desses registros.

### Walkthrough reproduzível nos dois editores (VTX-285, 17/12/2026)

Roteiro idêntico para Cursor e VS Code, para a evidência real ser comparável.
A tarefa de ensaio é sintética e descartável (corrigir uma frase em documento
de exemplo, com teste de contrato), sem segredo, dado real, custo ou
publicação. Quem executa é Samuel, nos editores dele (piloto VTX-279); este
roteiro não é a execução.

1. Abrir o repositório no editor e registrar o que carregou e o que não
   carregou (regras, prompts, tasks), com versão do editor e data/hora UTC
   de início. Diferença de carregamento vira tarefa, não se corrige no ato.
2. Pedir em linguagem natural, com o mesmo texto nos dois editores:
   "execute a tarefa de ensaio do walkthrough VTX-285 e abra o PR".
   Anotar o instante do pedido: é o marco zero do tempo ativo.
3. Conferir se o agente leu as instruções do repositório e o cartão da
   tarefa antes de editar; registrar os arquivos que ele declarou ler.
4. Execução em branch própria: implementação, teste, ruff e suíte antes do
   push, diário com uma entrada. Pausas do humano são espera, não ativo.
5. PR aberto: registrar número, HEAD e instante de abertura. CI vermelho
   volta como correção registrada, sem apagar o registro da falha.
6. Revisão independente (quem não produziu): veredito na HEAD exata,
   correção pelo revisor se houver achado, CI verde na HEAD final.
7. Merge só com CI verde e veredito na HEAD final; registrar instante do
   merge e confirmar `merged=true`. Fechar o registro do ensaio no mesmo
   pacote ou em PR de reconciliação nomeado.

Tempos, sempre separados e nunca somados num número só:

- **tempo ativo**: do pedido ao PR pronto, menos as esperas declaradas;
- **espera humana**: intervalos em que o ensaio aguardou Samuel;
- **espera de CI/revisão**: do push à CI verde e ao veredito;
- **tempo de ciclo do PR**: `merged_at - created_at` da API, como na tabela
  acima; não mede esforço nem tempo de editor.

Aprovações contadas por ato, não por impressão: cada aprovação é um ato
rastreável com quatro campos obrigatórios — `tipo`, `quem`, `o_que` e
`quando` (instante ISO 8601 em UTC). Só contam os tipos
`cartao_aprovado`, `veredito_revisao` e `decisao_registrada`; em
qualquer tipo, `quem` é diferente do produtor/autor do PR — cartão ou
decisão do próprio produtor é autoaprovação e não conta. Merge
(inclusive `merged=true`), CI verde, comentário do autor e silêncio são
resultado ou ausência de ato, nunca aprovação, e não entram na contagem.
Ato sem tipo permitido, sem identidade canônica (sem hífen final ou
duplicado disfarçando o produtor), com identidade do produtor,
repetido (mesmo tipo, quem, o_que e instante, em qualquer grafia
equivalente de o_que — caixa, espaço, pontuação ou acento — ou do
instante), com instante no futuro, com `o_que` só invisível, filler
ou pontuação ou sem instante válido não conta e invalida o registro.
O `quando` é canônico (`AAAA-MM-DDTHH:MM:SS[.ffffff]Z` ou `+00:00`;
semana ISO, formato básico, espaço no lugar do `T`, sem segundos,
vírgula decimal, fração longa demais ou deslocamento com segundos
recusam) e nunca anterior ao roteiro (2026-12-17); `o_que` com
controle, formato/invisível (tag, bidi, seletor de variação), uso
privado ou não atribuído, `o_que` só com letra modificadora,
duplicado disfarçado por homóglifo visualmente idêntico e identidade
de um caractere ou só dígito também recusam. O
registro de cada ensaio traz: editor e versão,
o que carregou/não carregou, pedido, branch, PR, HEAD final, os quatro
tempos, a lista de atos de aprovação e o resultado (merge ou bloqueio
nomeado). Sem esse registro completo nos dois editores, o aceite da VTX-285
não fecha.

### Checklist de aceite e pendências

- [x] Fluxo de referência do pedido ao merge descrito, com responsabilidades
      e portão de CI/veredito na HEAD exata.
- [x] Histórico de cinco PRs mesclados e seus intervalos abertura → merge
      conferidos pela API GitHub.
- [ ] Execução real identificada no Cursor, com artefato/PR e evidência do
      percurso completo.
- [ ] Execução real identificada no VS Code, com artefato/PR e evidência do
      percurso completo.
- [ ] Tempo ativo medido separadamente em cada editor; os intervalos acima
      são somente tempos de ciclo de PR.
- [ ] Aprovações contadas por execução, com ato e identidade aprovadora
      verificáveis; os comentários existentes não comprovam aprovações.
- [x] Walkthrough ponta a ponta reproduzível descrito acima, idêntico para
      Cursor e VS Code, com tempos separados e aprovações por ato.
- [ ] Walkthrough executado nos dois editores reais e revisão independente
      do aceite (dono Samuel, piloto VTX-279).

**Status honesto:** VTX-285 permanece parcial/em andamento. Não declarar
conclusão até que as evidências pendentes sejam produzidas e revisadas.
