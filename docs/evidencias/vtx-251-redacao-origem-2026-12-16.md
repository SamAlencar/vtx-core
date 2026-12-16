# Evidência — VTX-251: redação de origem em falhas do backup

Data: 2026-12-16
Base do produtor: `9707c1666bec1a352d3689abee558c4a8c3f57dd`; a revisão sincronizou o PR com a main vigente (HEAD/base finais no veredito de revisão).

## Alteração

- O relatório JSON do `scripts/backup.py` substitui a URL de origem (e a variante com/sem sufixo `.git`, que o Git pode normalizar) por `[origem redigida]` quando uma operação Git falha.
- A mudança evita registrar no relatório o endereço de um repositório privado que aparece na representação do comando de subprocesso.
- A falha continua marcada como `status: falha`; não altera o código de saída nem converte falha em sucesso.

## Regressão

Foi adicionado `test_relatorio_redige_url_de_origem_quando_git_falha` em `tests/test_backup.py`. O teste injeta uma falha sintética de `git clone`, lê o relatório JSON produzido e verifica que nem a URL de origem nem a variante sem `.git` aparecem e que o marcador de redação aparece.

## Limites

- O teste é sintético e não executa backup de repositório real.
- Nenhum manifesto real, URL privada, credencial ou destino externo foi usado.
- O aceite operacional da VTX-251 continua pendente: manifesto real autorizado, destino externo independente já disponível, inventário e política de cobertura para ativos fora do Git, classificação/frequência/retenção por classe e metas de RPO/RTO (destino com custo é decisão A2 de Samuel), e restauração operacional documentada com data, ativo, integridade, tempo medido e desvios.
- Nenhum custo, serviço, conta ou credencial foi criado ou utilizado.

## Verificação

A regressão é executada pelo CI do PR e foi reproduzida localmente pela revisão (a primeira versão do teste escrevia `\n` literal no manifesto e falhava; corrigida na revisão). O resultado na HEAD final consta do veredito de revisão; nenhuma declaração de aprovação precede esse resultado.
