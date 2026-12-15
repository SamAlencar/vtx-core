# VTX-301 — validação no bootstrap Python

Data: 15/12/2026

## Incremento

O bootstrap agora executa `scripts/validar_templates.py --root <destino>` depois de copiar o esqueleto, materializar arquivos geridos e substituir o nome do projeto. O comando só informa criação concluída depois que o perfil declarativo e os contratos condicionais passam na validação.

O caminho padrão do bootstrap continua sendo `--tipo python`, que copia `templates/projeto`. O mesmo pós-condição é aplicada aos tipos `api`, `site` e `web`, evitando que qualquer esqueleto publicado pelo bootstrap seja entregue com contrato inválido.

## Evidência automatizada

- `tests/test_validar_templates.py::test_bootstrap_python_so_conclui_apos_validar_contratos`: confirma perfil gerado, execução do validador pelo próprio bootstrap e retorno sem erros.
- Os testes existentes continuam cobrindo perfil interno/baixo/planejamento, cliente/alto/operação, omissão física de runbook/suporte, justificativa de não aplicabilidade, obrigatoriedade por perfil e gate de segurança.
- O teste dos esqueletos `api`, `site` e `web` também confirma a execução do gate durante o bootstrap.

## Limites

Não altera contratos ou conteúdo de projetos já gerados; o gate ocorre somente durante a criação de novos projetos. Não cria serviços, contas, buckets, credenciais, segredos, deploy ou custos. Nenhuma decisão A2 é tomada. VTX-301 permanece parcial.

## Estado da verificação

Aguardar CI integral e revisão independente na HEAD exata do PR. O produtor não mescla.
