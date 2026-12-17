# Evidência — VTX-061 fechamento do bootstrap e da sincronização de regras (2026-12-17)

## Reverificação

Sobre a main `0c8f9e04f3e524b6a8efd638d96ca63be8157c85` ao despachar
(reconferida em `68540ef11bba0571ec4c37c7ec139c7d468820e9` ao fechar o
pacote, com os arquivos do escopo idênticos nas duas), pela API do
helper: mestre `backlog/projeto.yaml` com a VTX-061 em `a fazer`
(defasado), entregáveis `scripts/bootstrap_projeto.sh` (100755) e
`scripts/sincronizar_regras.py` (100755) presentes com testes, diário
de 2026-12-11 com entrada `concluído`, diário de 2026-12-17 sem
entrada da tarefa, ROADMAP de pendentes sem a VTX-061 (status efetivo
já `concluído`) e nenhuma menção à tarefa em `backlog/decisoes.yaml`.
O PR #97 foi reverificado como mesclado (`merged=true`, merge
`fc568f4ff91977b2e1bf1d39120436501cd85cfe`) e o PR #98, que registrou
a conclusão, também (`merged=true`, merge
`8a674b0b27bb6ded667f3fe698ed57ab3542cf85`).

## Lacunas reais reproduzidas só com sintético

- Sincronização: arquivo gerido como link simbólico para outro arquivo
  do cliente passava na validação (o alvo resolvia dentro do destino) e
  a cópia sobrescrevia esse outro arquivo, contra o contrato de não
  tocar o resto; link no diretório pai criava a regra no lugar errado,
  onde o editor não a carrega. Hardlink escrevia no inode compartilhado
  fora do destino. Diretório no lugar de arquivo gerido e componente
  pai como arquivo comum derrubavam a cópia no meio, com escrita parcial
  e traceback.
- Bootstrap: a cópia sai da árvore de trabalho do template, então
  `.env` local com valor, `.git` aninhado (histórico/remotos do
  template, e o `git init` do cliente era pulado), `.venv`, FIFO e link
  simbólico para fora da máquina de quem gerou vazavam para o projeto
  do cliente. Destino dentro do vtx-core só era recusado pela
  sincronização, depois da cópia já despejar o template numa subpasta
  do vtx-core. Nome só de pontos (`..`) era aceito.

## Entrega

- `scripts/sincronizar_regras.py`: pré-voo fail-closed em
  `validar_destino` — nenhum componente de caminho gerido pode ser link
  simbólico (interno ou externo), arquivo gerido existente precisa ser
  regular de um único link, componente pai existente precisa ser
  diretório; recusa com código 2 antes de qualquer escrita, também no
  `--verificar`. Falha de cópia vira mensagem com código 2, sem
  traceback.
- `scripts/bootstrap_projeto.sh`: destino dentro do vtx-core (inclusive
  por link simbólico, pelo caminho canônico) recusado antes de criar ou
  copiar; depois da cópia saem `.git` aninhado (diretório ou arquivo),
  `.env` e variantes com valor local (só `*.example` fica), `.venv`,
  arquivo especial e link simbólico para fora do destino ou quebrado
  (com aviso; link interno válido fica); nome do projeto começa com
  letra ou número.
- `tests/test_sincronizar_regras.py` e `tests/test_bootstrap_limpeza.py`:
  regressões sintéticas dos casos acima, conferindo ausência de escrita
  parcial e que o arquivo de fora fica intacto.
- `knowledge/templates/projeto.md`: garantias do bootstrap e da
  ressincronização documentadas na seção de uso.
- Mestre reconciliado de `a fazer` para `concluído`, com nota sem apagar
  histórico; diário de 2026-12-17 com uma entrada `concluído`;
  frequência do produtor registrada (218 registros, ids únicos).
- ROADMAP somente pelo gerador oficial: sem diff esperado, porque o
  status efetivo, o título e o entregável não mudam; paridade conferida
  no gate de qualidade do CI. O gerador não foi executado localmente
  (sem checkout completo nesta rota), declarado.

## Declaração de reuso

Reusados sem duplicar: o bootstrap, a lista única `GERIDOS` e os testes
já na main (PR #97 e endurecimentos posteriores de backup, lote e
inventário), a limpeza de caches existente no bootstrap, o documento do
template, o padrão de reconciliação formal das entregas de 2026-12-17 e
o formato de evidência e de frequência vigentes. Nenhum documento de
conhecimento novo foi criado.

## Limites

Fechamento sujeito a CI verde e veredito independente na HEAD final
exata; produtor não revisa nem mescla o próprio PR. Ruff indisponível
localmente e suíte completa só no CI, declarados; localmente rodaram
`bash -n`, compilação dos arquivos alterados, 6 testes de sincronização
numa raiz sintética com as origens `GERIDOS` fictícias e o bootstrap
num núcleo sintético mínimo (cenários de vazamento, destino interno e
nome inválido), todos verdes. Sem A2 executada, custo, publicação,
segredo, dado real ou pessoal ou mudança administrativa; sondagens só
com sintético.
