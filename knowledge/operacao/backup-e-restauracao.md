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

O script scripts/backup.py executa, para cada repositório listado:

1. Cria um espelho Git (git clone --mirror) ou atualiza o espelho existente.
2. Recusa sobrescrever um destino que não seja espelho ou cuja URL de origem
   tenha mudado em relação ao manifesto.
3. Executa git fsck --full --strict.
4. Clona o espelho para uma pasta temporária e valida novamente a integridade.
5. Compara todas as refs restauradas com as refs do espelho.
6. Grava relatório JSON com horário UTC, repositórios, quantidade de refs e
   resultado do ensaio.

Exemplo de manifesto local:

    vtx-core https://github.com/SamAlencar/vtx-core.git
    outro-repo git@github.com:organizacao/outro-repo.git

Execução:

    python scripts/backup.py --manifesto /caminho/seguro/repositorios.txt --destino /volume-externo/vtx-backups

Use autenticação Git já configurada no ambiente (Credential Manager ou SSH
agent). Não passe tokens na URL, na linha de comando ou no manifesto. O destino
deve ser montado em volume independente; uma pasta no mesmo disco da máquina
de trabalho não satisfaz, por si só, o requisito de cópia externa resiliente.

## Limitações explícitas

O espelho Git preserva refs e objetos Git. Não preserva automaticamente:
issues, pull requests, comentários, Actions, releases anexos, secrets,
variáveis, regras de proteção, configurações do repositório, wikis armazenadas
separadamente ou objetos Git LFS. Esses ativos exigem inventário e estratégia
próprios antes do aceite integral.

## Ensaio e evidências

Cada execução deve registrar data/hora, duração, repositórios abrangidos,
refs, falhas e local do relatório. O teste automatizado usa um repositório Git
local descartável. O aceite operacional exige execução sobre o manifesto real
e restauração independente documentada.

Backup sem ensaio de restauração é esperança, não backup.
