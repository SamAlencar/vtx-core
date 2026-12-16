# VTX-277 — fechamento da partida plug and play

Data: 2026-12-16

## Aceite conferido item a item

Aceite do mestre: "Um comando instala hooks, confere ferramentas, valida o
ambiente e diz o próximo passo; abrir o editor sem conhecimento prévio deixa
o time pronto."

| Item | Evidência |
|---|---|
| Um comando | `python3 scripts/partida.py` (Windows: `py -3 scripts/partida.py`), documentado no README |
| Instala hooks | Instala `.githooks/pre-push` no diretório de hooks do clone, sem `core.hooksPath`, sem sobrescrever hook de terceiros (texto, binário, symlink ou não regular) e de forma idempotente sobre o hook próprio |
| Confere ferramentas | Exige Git no PATH e Python 3.12+ e executa `scripts/doctor.py` (toolchain e ferramentas); doctor vermelho interrompe antes de instalar o hook, com instrução de repetir a partida |
| Valida o ambiente | Diagnóstico estrutural cobre cartão de partida, instruções, regras do Cursor, prompts, backlog, o próprio doctor, o hook versionado e a tarefa de abertura do editor; ausência falha nomeando o caminho |
| Diz o próximo passo | Saída final indica ler `AGENTS.md`/instruções e solicitar uma tarefa ou informar um ID do backlog |
| Abrir o editor deixa pronto | `.vscode/tasks.json` agenda a partida em `folderOpen` (VS Code e editores compatíveis, como Cursor), com `python3` no Linux/macOS e `py -3` no Windows |

## Lacunas fechadas neste pacote

O incremento de 2026-12-15 (`docs/evidencias/vtx-277-partida-2026-12-15.md`)
já estava na main, mas a tarefa seguia aberta com a parcial nomeada de
abertura real do editor. Este pacote fecha o que faltava no próprio comando:

- `main()` sem cobertura: `--check-only` não instala hook, doctor verde
  instala, doctor vermelho não instala, estrutura incompleta falha antes do
  doctor — tudo sob teste em `tests/test_plug_play.py`.
- Diagnóstico não conferia `scripts/doctor.py`, `.githooks/pre-push` nem
  `.vscode/tasks.json`: uma cópia incompleta passava e só quebrava depois.
- A tarefa de abertura chamava `python`, que pode não existir onde só há
  `python3` (Linux/macOS) — agora usa `python3` e `py -3` no Windows, sob
  teste de contrato do JSON.
- Reinstalação sobre o hook próprio (atualização do hook versionado) sob
  teste de idempotência.

## Limites nomeados

- A abertura real nos editores do Samuel, incluindo a autorização inicial de
  tarefas de pasta que o editor pode exigir na primeira abertura, é o piloto
  VTX-279 — fora do aceite deste comando, como já registrado para VTX-139 e
  VTX-063. Nenhuma execução real de editor é afirmada aqui.
- A partida não instala Git, Python, extensões ou dependências de sistema,
  não cria credenciais e não altera configurações globais.
- O hook local não substitui as proteções do servidor GitHub nem impede
  bypass deliberado com `--no-verify`.

Sem A2, custo, conta, segredo, dado pessoal ou publicação. Produtor não
mescla o próprio PR; fechamento sujeito a CI verde e revisão independente
na HEAD exata.
