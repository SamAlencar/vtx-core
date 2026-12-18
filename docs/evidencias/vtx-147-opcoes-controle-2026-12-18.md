# VTX-147 — lacuna residual em valores de opções do mountinfo (18/12/2026)

## Estado e base

Continuação documental da parcial nomeada VTX-147 após o PR #753
incorporado. Base solicitada/reconciliada: `main`
`c73e69ee980ff939655751236f98eaf789fcec2f`. A branch desta PR
parte exatamente dessa HEAD. O PR #753 permanece histórico e não foi
alterado.

## Lacuna observada no código existente

Leitura estática de `scripts/sandbox_agente.py`, função
`_pontos_de_montagem()` / helper `opcoes_validas()`:

- A expressão regular aceita `=[^,]*` como valor sem excluir
  caracteres de controle C0/DEL nem CR. A validação de escape octal
  verifica barras invertidas, mas não rejeita controle cru dentro do
  valor.
- A coerência `rw`/`ro` é verificada por tokens exatos em cada campo.
  A regra não examina de forma semântica valores de opções/super-opções
  que expressem o modo oposto, portanto há espaço para uma forma
  contraditória com valor escapar dessa comparação.

Esta é uma lacuna identificada por inspeção do código atual, não uma
correção implementada. Nenhum arquivo executável ou teste foi alterado
nesta rodada. Não afirmar que a lacuna está fechada.

## Plano de fechamento fail-closed, sem sobrebloquear mountinfo real

A implementação deve permanecer no mesmo parser e nos mesmos testes,
sem segundo validador. Acrescentar somente regras para:
1. rejeitar controle cru (incluindo CR, LF, NUL, demais C0 e DEL) em
   valor de opção/super-opção, mantendo escapes octais válidos do kernel
   nos campos em que o kernel os emite;
2. rejeitar `rw`/`ro` usados como chave com valor (por exemplo,
   `rw=ro` ou `ro=rw`) tanto em opções de montagem quanto em
   super-opções: esses flags são tokens sem valor; não comparar os
   tokens bare `rw`/`ro` entre os dois campos, pois opções por-montagem
   e superbloco podem legitimamente divergir em bind remounts;
3. preservar valores legítimos de opções não relacionadas, opções
   conhecidas com valores, sistemas de arquivos reais e mountinfo real
   do ambiente.

Casos de regressão propostos, todos sintéticos: valor com CR; valor
com TAB/LF e outro controle C0; DEL; modo oposto codificado como valor
em opções de montagem; modo oposto codificado como valor em
super-opções; conflito entre os dois campos; e valores comuns legítimos
em opções não relacionadas. Positivos obrigatórios: mountinfo real do
ambiente e exemplos legítimos com valores que contenham pontuação
permitida, sem controles crus. Não usar mountinfo, caminho, nome de
usuário ou conteúdo de cliente real como fixture.

## Verificação e limitação desta rodada

A rota autorizada foi somente o conector GitHub, sem clone. Esse
conector permite leitura/escrita de conteúdo e consulta de PR/CI, mas
não executa comandos no checkout; portanto `ruff`, testes locais e
gerador de ROADMAP não foram executados. Por exigência do fluxo, esta
entrega é exclusivamente documental. Não há evidência de teste novo,
de correção executável, nem de CI desta PR até que GitHub Actions rode.

O ROADMAP não foi editado manualmente. Como o status da tarefa não muda,
a linha de VTX-147 deve permanecer no ROADMAP gerado sem alteração; a
paridade fica sujeita ao gate automatizado do CI, não declarada como
verificada localmente.

## Reconciliação de estado

- Mestre `backlog/projeto.yaml`: VTX-147 preservada como
  `em andamento`, com as pendências anteriores e esta lacuna residual.
- Diário `backlog/2026-12-18.yaml`: uma continuação acrescentada à
  entrada existente, sem criar segunda entrada nem alterar status.
- Frequência: linha declarada do produtor em
  `registro/frequencia-acesso/2026-12.jsonl`, ID
  `2026-12-18-vtx-147-produtor-opcoes-controle`, PR #768. A união
  verificada tinha 296 registros e 296 IDs únicos antes da inclusão;
  passa a 297 registros/IDs únicos. Registra arquivos consultados ou
  reutilizados, não usuários nem tráfego.
- INDEX atualizado para apontar esta evidência complementar.
- ROADMAP não editado diretamente.

## Declaração de reuso

Reutilizados, sem duplicar: `scripts/sandbox_agente.py` como fonte
canônica a corrigir; `tests/test_sandbox_agente.py` como suíte canônica
para regressões sintéticas; parser de mountinfo e helper
`opcoes_validas()`; guia `knowledge/seguranca/sandbox-codigo-ia.md`;
evidência do PR #753; mestre, diário, INDEX e instrumento existente de
frequência. Nenhuma dependência, ferramenta, fixture real ou segundo
validador foi criado. Não foi copiado código externo.

## Parcial nomeada e limites de Samuel

VTX-147 continua **em andamento**. Permanecem inalteradas, sob
responsabilidade de Samuel: imagem aprovada para o host; agente real
(não sintético) em worktree descartável com essa imagem; imposição no
runtime Cursor/VS Code, vinculada à VTX-279. Esta rodada não executou
A2, publicação, custo, pull, uso de segredo, dados reais/pessoais,
agente real ou mudança administrativa. Produtor não revisa nem mescla
o próprio PR.
