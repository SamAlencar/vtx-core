# Inventário do arsenal de scripts

> VTX-076 · F10 — Automação  
> Estado desta entrega: inventário inicial documentado; frequência e economia de tokens ainda não foram medidas em telemetria.

## Objetivo e método

Identificar rotinas recorrentes do desenvolvimento que justificam um comando reproduzível, priorizando frequência, redução de repetição/contexto e risco de erro manual. O inventário foi construído a partir do backlog mestre, dos scripts já existentes e dos fluxos documentados no repositório.

**Limite da evidência:** não há histórico quantitativo de invocações por rotina nem medição de tokens por execução. Portanto, as classes abaixo são estimativas qualitativas para ordenar o trabalho, não métricas observadas. Medir frequência e economia real será uma validação posterior, sem bloquear a seleção inicial.

## Rotinas candidatas do arsenal

| Ordem | Rotina / referência | Frequência esperada | Economia de repetição/contexto | Prioridade | Resultado esperado |
|---|---|---|---|---|---|
| 1 | Pré-verificação de PR — VTX-078 | Alta: a cada PR | Alta: agrega comandos e resultados num resumo único | P1 | Executar verificações já existentes e apresentar comandos, códigos de saída e falhas, sem substituir CI nem revisão humana. |
| 2 | Verificação de dependências e segredos — VTX-079 | Alta em PRs; recorrente em manutenção | Alta: padroniza chamadas e evita inspeções manuais repetidas | P1 | Orquestrar ferramentas existentes (por exemplo, npm audit, pip-audit, osv-scanner e Gitleaks), sem alterar políticas, permissões ou configuração de segurança. |
| 3 | Prontidão pré-deploy — VTX-080 | Média: antes de cada release | Alta: checklist consolidado reduz omissões e coleta repetida | P2 | Verificar testes/build, presença de variáveis exigidas (somente nomes; nunca valores), migrações, observabilidade e plano de rollback. Apenas diagnóstico; nunca executar deploy. |
| 4 | Seleção da próxima tarefa e montagem de contexto — scripts existentes | Alta: por sessão/tarefa | Alta: reduz buscas e leitura de contexto irrelevante | Já atendida | Reutilizar `scripts/proxima_tarefa.py` e `scripts/pacote_contexto.py`; não criar duplicatas no arsenal. |
| 5 | Validação do backlog, ROADMAP e links — scripts existentes | Alta: em alterações documentais/PRs | Média/alta: consolida validações repetidas | Já atendida | Reutilizar `scripts/validar_backlog.py`, `scripts/gerar_roadmap.py` e `scripts/verificar_links.py`; o ROADMAP continua sendo gerado pelo gerador oficial. |
| 6 | Diagnóstico e partida do ambiente — scripts existentes | Média: abertura/troca de ambiente | Média: evita diagnóstico manual repetido | Já atendida | Reutilizar `scripts/doctor.py` e `scripts/partida.py`; não duplicar bootstrap nem instalar dependências automaticamente. |

## Critérios de priorização

1. **Frequência:** rotinas executadas em quase toda PR ou tarefa vêm antes de rotinas ocasionais.
2. **Economia de contexto:** preferência por uma saída curta e estruturada com comandos executados, status e caminhos de evidência, em vez de reproduzir logs extensos.
3. **Reuso:** chamar ferramentas e scripts já adotados; não criar uma segunda implementação do mesmo controle.
4. **Falha segura:** propagar código de saída, distinguir ferramenta ausente de resultado aprovado e nunca converter ausência de evidência em sucesso.
5. **Escopo limitado:** cada script deve ter entrada/saída documentada, modo somente leitura por padrão e testes determinísticos com fixtures sintéticas.

## Sequenciamento e fronteiras

- **VTX-076:** este inventário é o entregável desta tarefa.
- **VTX-078, VTX-079 e VTX-080:** são itens separados do backlog, dependem de VTX-076 e não são implementados nem declarados concluídos por este documento.
- **VTX-077:** permanece cancelada; não recriar scaffold que duplica `scripts/bootstrap_projeto.sh`.
- **VTX-081:** permanece aguardando suas dependências e refinamento próprios.
- Nenhuma rotina deste inventário autoriza publicação, deploy, alteração de permissões, uso de credenciais ou serviço pago. A verificação de prontidão termina em relatório; não executa ações externas.
- Os scripts de qualidade e segurança previstos no backlog F10 devem apenas encapsular verificações explicitamente delimitadas. Este inventário não altera os gates, políticas, workflows ou controles pertencentes às frentes responsáveis por qualidade e segurança.
- Não foram adicionadas bibliotecas, dependências, serviços externos ou dados reais.

## Aceite e pendências

- [x] Entregável `scripts/arsenal/INVENTARIO.md` criado.
- [x] Rotinas candidatas relacionadas ao backlog F10 identificadas e ordenadas qualitativamente.
- [x] Scripts já existentes identificados para evitar duplicação.
- [x] Limites de execução, segurança, custo e publicação explicitados.
- [ ] Medir frequência e economia de tokens com evidência de uso real; não há telemetria suficiente nesta etapa.
- [ ] Revisão independente e CI verde na HEAD exata do PR.

**Status:** VTX-076 permanece **em andamento** até revisão independente, CI verde e avaliação da pendência de medição. Esta entrega é um **PARCIAL**: inventário inicial documentado, sem métricas empíricas de frequência ou economia de tokens.
