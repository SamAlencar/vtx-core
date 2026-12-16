# Evidência — VTX-251: redação de origem em falhas do backup

Data: 2026-12-16
Base: `9707c1666bec1a352d3689abee558c4a8c3f57dd`

## Alteração

- O relatório JSON do `scripts/backup.py` substitui a URL de origem por `[origem redigida]` quando uma operação Git falha.
- A mudança evita registrar no relatório o endereço de um repositório privado que aparece na representação do comando de subprocesso.
- A falha continua marcada como `status: falha`; não altera o código de saída nem converte falha em sucesso.

## Regressão

Foi adicionado `test_relatorio_redige_url_de_origem_quando_git_falha` em `tests/test_backup.py`. O teste injeta uma falha sintética de `git clone`, lê o relatório JSON produzido e verifica que a URL de origem não aparece e que o marcador de redação aparece.

## Limites

- O teste é sintético e não executa backup de repositório real.
- Nenhum manifesto real, URL privada, credencial ou destino externo foi usado.
- O aceite operacional da VTX-251 continua pendente: manifesto real autorizado, destino externo independente já disponível, inventário e política de cobertura para ativos fora do Git, e restauração operacional documentada.
- Nenhum custo, serviço, conta ou credencial foi criado ou utilizado.

## Verificação

A regressão está incluída para execução pelo CI do PR. Não se declara resultado de teste local ou CI antes da execução na HEAD do PR.
