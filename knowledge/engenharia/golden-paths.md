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
4. Execução em PRs temáticos, um por vez, com verificações antes de cada push.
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
- [ ] Walkthrough ponta a ponta reproduzível nos dois editores e revisão
      independente do aceite.

**Status honesto:** VTX-285 permanece parcial/em andamento. Não declarar
conclusão até que as evidências pendentes sejam produzidas e revisadas.
