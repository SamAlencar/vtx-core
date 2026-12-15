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

Pedido: "inclua o lote de tarefas e execute". O caminho real, nos dois editores:

1. Humano abre o repositório e pede em linguagem natural.
2. Agente lê instruções e cartão de partida, escolhe papel pelo roteador.
3. Tarefas entram no backlog com aceite e tamanho; ROADMAP regenerado.
4. Execução em PRs temáticos, um por vez, ruff e suíte antes de cada push.
5. Revisor independente confere CI e diff; correção volta em novo push.
6. Merge só com CI verde e veredito na HEAD exata; diário registra o estado.
7. Aprovações do humano: só os cartões de escrita e merge, agrupados.

Evidência deste exemplo: PRs #144 a #150 em 12/12/2026.
