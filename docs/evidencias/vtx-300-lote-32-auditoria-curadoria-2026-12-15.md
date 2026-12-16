# VTX-300 — auditoria de evidências da curadoria (lote 32)

Data: 15/12/2026  
Base de verificação: `05c85b2e951d1f239eb1780aea972d8d68250d9a` (main após merge do PR #392)

## Escopo e método

Após o lote 31, foram selecionados os dez próximos registros de desenvolvimento com `curadoria: pendente`, respeitando a ordem do catálogo e ignorando registros operacionais intercalados:

1. `knowledge/templates/memoria-projeto/observacoes.md`
2. `knowledge/templates/memoria-projeto/padroes.md`
3. `knowledge/templates/memoria-projeto/troubleshooting.md`
4. `knowledge/engenharia/mapa-de-codebase.md`
5. `knowledge/engenharia/arquitetura-de-software.md`
6. `knowledge/ferramentas/bibliotecas-e-recursos.md`
7. `knowledge/ferramentas/README.md`
8. `knowledge/templates/projeto.md`
9. `knowledge/engenharia/evals-de-ambiente.md`
10. `knowledge/engenharia/golden-paths.md`

Os dez documentos foram lidos individualmente na base indicada. A proveniência declarada foi confrontada com os arquivos alterados nos PRs de origem: #191 (modelos do memory bank), #13 (mapa, arquitetura e bibliotecas/recursos), #3 (catálogo de ferramentas), #101 (template de projeto) e #126 (evals e golden paths). As referências locais declaradas nos registros foram verificadas por teste de contrato contra a árvore do repositório.

A auditoria distingue proveniência e existência do artefato de adoção, execução sustentada, aceite de maturidade, proprietário documental e revisão formal.

## Registros verificados individualmente

| Documento | Proveniência conferida | Evidência observada | Lacuna que impede promoção |
|---|---|---|---|
| `memoria-projeto/observacoes.md` | PR #191, que incluiu o modelo no memory bank. | Modelo tipado para notas `decision`, `bugfix` e `security_alert`, com campos de validade, data e ponteiro. | O arquivo contém apenas placeholders; não há notas reais preenchidas, responsável documental ou revisão datada no catálogo. |
| `memoria-projeto/padroes.md` | PR #191, que incluiu o modelo no memory bank. | Modelo para padrões locais recorrentes, com origem, caminho, descrição e justificativa. | Não há padrões reais registrados nem evidência de uso recorrente; responsável documental e revisão datada ausentes no catálogo. |
| `memoria-projeto/troubleshooting.md` | PR #191, que incluiu o modelo no memory bank. | Modelo de troubleshooting com sintoma reproduzível, tentativa que falhou e solução. | O arquivo contém apenas o exemplo vazio; não comprova casos reais registrados, reaproveitamento de solução ou revisão formal. |
| `engenharia/mapa-de-codebase.md` | PR #13, que criou o método e o modelo de mapa por projeto. | Define fonte de verdade, leitura seletiva, geração local, atualização incremental e checklist; distingue mapa de arquitetura e memory bank. | O guia e o exemplo não comprovam mapas reais conferidos em repositórios de projeto, atualização no mesmo PR ou aceite de uso sustentado. |
| `engenharia/arquitetura-de-software.md` | PR #13, que criou a referência de arquitetura e C4/ADR. | Documenta estilos, atributos de qualidade, níveis C4, critérios de ADR, governança A2 e checklist. | A referência e o exemplo ilustrativo não comprovam documentos de arquitetura aceitos em projetos concluídos, metas medidas ou ADRs efetivamente aplicados. |
| `ferramentas/bibliotecas-e-recursos.md` | PR #13, que criou a política de descoberta e avaliação de recursos. | Define critérios de licença, manutenção, segurança, custo em tokens, encaixe e dados; descreve revisão e restrições para skills/MCP. | A política e os exemplos não comprovam auditoria funcional completa, adoção sustentada ou resultados de pilotos dos candidatos descritos. |
| `ferramentas/README.md` | PR #3, que estruturou o catálogo e a matriz ferramenta × fluxo. | Define categorias, modelo de ficha, critérios de adoção, matriz e revisão periódica; encaminha decisão de custo e adoção ao Samuel. | A estrutura e a matriz documental não comprovam uso efetivo por projeto, revisão periódica executada ou aceites de adoção atualizados. |
| `templates/projeto.md` | PR #101, que alterou o template de repositório de cliente e seus contratos de bootstrap. | Documenta tipos de bootstrap, artefatos, CI, ressincronização e fronteiras de aprovação/publicação. | O procedimento não comprova bootstrap completo e aceito em repositório real de cliente, nem sincronização sustentada após mudanças. |
| `engenharia/evals-de-ambiente.md` | PR #126, que atualizou o guia no pacote de qualidade e exemplos. | Define quatro cenários para avaliar agentes limitados e orienta converter cenários em testes ou checklist com evidência. | Não há resultados de execução, baseline, comparação entre modelos/ambientes ou evidência de evals repetidos e acompanhados. |
| `engenharia/golden-paths.md` | PR #126, que atualizou os exemplos anotados no pacote de qualidade. | Apresenta caminhos de referência e evidência parcial VTX-285, delimitando tempos de ciclo e ausência de prova de aprovações independentes. | O próprio documento mantém pendentes execuções completas no Cursor e VS Code, medição de tempo ativo e walkthrough revisado; não comprova aceite integral da VTX-285. |

## Resultado

- Selecionados e inspecionados: **10/10**.
- Promovidos para curadoria completa: **0**.
- Mantidos explicitamente em `curadoria: pendente`: **10/10**.
- Campos não inferidos: maturidade, proprietário, data e intervalo de revisão.
- Contagem antes e depois: **110 registros; 104 pendentes; 6 completos; 0 sem registro**.
- Proveniência: cinco PRs de origem conferidos por seus arquivos alterados; os dez documentos existem na base de verificação.
- Referências locais: verificadas pelo teste de contrato adicionado neste lote.

Nenhum documento-fonte ou metadado do catálogo foi alterado. A existência de código, testes, exemplos ou histórico de PR não equivale a certificação de qualidade, maturidade, adoção ou operação.

## Limites e governança

Sem A2 nova, alteração de decisão, custo, conta, credencial, segredo, dado pessoal, permissão, deploy ou publicação. Nenhuma conta, serviço ou sistema externo foi acessado. ROADMAP não foi editado manualmente; a validação de paridade cabe ao job oficial. VTX-300 permanece parcial porque os registros continuam sem evidência conjunta suficiente para promoção da curadoria. VTX-010 permanece parcial e fora do escopo.

Produtor não mescla.
