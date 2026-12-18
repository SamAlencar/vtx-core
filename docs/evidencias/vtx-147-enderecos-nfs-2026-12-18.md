# VTX-147 — validação estrita de endereços NFS no mountinfo (18/12/2026)

## Estado e base

Follow-up da parcial nomeada VTX-147, após os PRs #776 e #783 incorporados. Base de produção: main informada no despacho, `450583583126eece60c3f45e1210a1e822f755fc`; reconciliação inicial pela API confirmou esse commit e nenhum PR aberto da VTX-147. Branch de trabalho criada sobre essa base. Operação exclusivamente pelo conector GitHub, sem clone.

## Lacuna identificada

A validação de `addr=`, `clientaddr=` e `mountaddr=` no mesmo `opcoes_validas()` aceitava uma expressão regular permissiva: IPv4 com octeto acima de 255, IPv6 malformado e grafia numérica Unicode podiam ser tratados como endereço. A forma DNS pontuada já aceita foi preservada.

## Correção e regressões sintéticas

- A validação de IP passa pela biblioteca padrão `ipaddress`, aceitando apenas IPv4/IPv6 válidos.
- Se não for IP, o valor continua aceito como DNS pontuado somente com rótulos ASCII válidos (1–63 caracteres, sem hífen nas bordas e limite total de 253); nomes numéricos pontuados inválidos não recaem como DNS.
- Não foi criado parser paralelo. As três chaves continuam usando o mesmo contrato e a mesma validação do mountinfo.
- Regressões sintéticas acrescentadas a `tests/test_sandbox_agente.py`: IPv4 fora da faixa, IPv6 inválido, dígitos Unicode e controles DNS válidos, além dos IPs v4/v6 já cobertos.
- Não se afirma execução local: a rota foi GitHub-only. Testes, lint, suíte completa e gate de qualidade permanecem a cargo do CI na HEAD final exata.

## Reconciliação e reuso

- Mestre e diário preservam VTX-147 como `em andamento`; nenhuma pendência foi concluída ou removida.
- Frequência do produtor registrada em união, IDs únicos, sem alterar registros anteriores.
- ROADMAP não editado diretamente; status, título e entregável não mudaram. Paridade deve ser conferida pelo gate oficial de qualidade.
- Declaração de reuso: `scripts/sandbox_agente.py` e `tests/test_sandbox_agente.py` foram reutilizados como implementação e contrato canônicos; guia `knowledge/seguranca/sandbox-codigo-ia.md`, INDEX, mestre, diário, esquema e registro de frequência foram consultados/reaproveitados. Nenhuma skill, dependência, ferramenta externa, fixture real ou segundo validador foi criado.

## Parcial nomeada e limites

VTX-147 continua **em andamento**, não concluída. Permanecem inalteradas, sob responsabilidade de Samuel: imagem aprovada para o host; agente real (não sintético) em worktree descartável com essa imagem; imposição no runtime Cursor/VS Code (piloto VTX-279). Esta rodada usou somente valores sintéticos; não executou A2, agente real, publicação, custo, segredo, dado real/pessoal ou mudança administrativa. Produtor não revisa nem mescla o próprio PR. CI integral e revisão independente devem ocorrer na HEAD final exata.
