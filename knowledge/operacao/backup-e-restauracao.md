# Backup e restauração

## Escopo e princípio

O backup de repositórios deve ficar fora do GitHub e ter restauração testada.
O destino precisa ser independente da conta/serviço de origem. A escolha de
armazenamento com custo, retenção paga ou infraestrutura adicional é decisão A2.

O automatizador é local e não escolhe provedor nem caminho de armazenamento:
o operador informa um manifesto e um destino externo. Não grave o manifesto
com URLs de repositórios privados neste repositório público. Mantenha-o em
arquivo local protegido ou em armazenamento privado.

## Procedimento automatizado

O script `scripts/backup.py` executa, para cada repositório listado:

1. Cria um espelho Git ou atualiza as refs existentes sem `--prune`, evitando
   que exclusões na origem apaguem refs já copiadas.
2. Executa `git fsck --full --strict` no espelho.
3. Cria um arquivo `.bundle` datado por execução, sem sobrescrever snapshots
   anteriores, e executa `git bundle verify`.
4. Restaura o bundle em diretório temporário, executa novo `fsck` e compara
   todas as refs restauradas com as refs do espelho.
5. Registra status, duração, quantidade de refs e nome do snapshot por
   repositório. Falhas individuais também são registradas; o processo retorna
   código diferente de zero se qualquer repositório falhar.
6. Grava um relatório JSON com timestamp no nome, preservando evidências de
   execuções anteriores.

URLs HTTP(S) com usuário/senha/token são rejeitadas para impedir que credenciais
sejam gravadas em relatórios ou mensagens. Use autenticação Git já configurada
no ambiente (Credential Manager ou SSH agent).

Exemplo de manifesto local:

    vtx-core https://github.com/SamAlencar/vtx-core.git
    outro-repo git@github.com:organizacao/outro-repo.git

Execução:

    python scripts/backup.py --manifesto /caminho/seguro/repositorios.txt --destino /volume-externo/vtx-backups

O destino deve ser montado em volume independente; uma pasta no mesmo disco da
máquina de trabalho não satisfaz, por si só, o requisito de cópia externa
resiliente.

## Limitações explícitas

O snapshot bundle preserva refs e objetos Git alcançáveis no momento da execução.
Não preserva automaticamente issues, pull requests, comentários, Actions,
releases anexos, secrets, variáveis, regras de proteção, configurações do
repositório, wikis armazenadas separadamente ou objetos Git LFS. Esses ativos
exigem inventário e estratégia próprios antes do aceite integral.

Os bundles datados são imutáveis por execução, mas sua retenção e cópia para
armazenamento externo ainda dependem de política operacional. A atualização do
espelho não usa `--prune`; refs removidas na origem podem permanecer no espelho,
enquanto cada bundle registra o conjunto de refs presente naquela execução.
O espelho usa a refspec `+refs/*:refs/*`, então um force push na origem
sobrescreve a ref correspondente no espelho na execução seguinte, e o `gc` pode
descartar os commits antigos. Só os bundles anteriores preservam esse estado:
a proteção contra force push depende da retenção dos bundles.

## Ensaio e evidências

Cada execução registra data/hora, duração total e por repositório, escopo,
snapshots, refs e falhas. O teste automatizado usa repositórios Git locais
descartáveis. O aceite operacional exige execução sobre o manifesto real e
restauração independente documentada.

Backup sem ensaio de restauração é esperança, não backup.
