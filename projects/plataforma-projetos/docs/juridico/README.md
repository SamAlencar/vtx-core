# Pacote jurídico — plataforma-projetos

> **MINUTAS DE TRABALHO — NÃO APROVADAS, NÃO VIGENTES E NÃO PUBLICADAS.**
> VTX-160 · 17/12/2026. Não é parecer jurídico, contrato assinado, aviso vigente nem prova de conformidade.

## Conteúdo
- termos-de-uso.md — minuta de termos;
- politica-de-privacidade.md — minuta de privacidade;
- mapa-de-dados.md — inventário preliminar.

## Portões e limites
1. VTX-031 (LGPD e compliance) está concluída com evidência (PR #650 mesclado; checklist do guia `knowledge/seguranca/lgpd-compliance.md` aplicado ao PRD do med-hub). A dependência técnica está satisfeita; ela não é parecer jurídico nem aprova estas minutas.
2. VTX-083 (papéis administrativos, jurídico/LGPD) segue parcial nomeada `aguardando`: a preparação dos papéis foi entregue (`knowledge/papeis/administrativos/`, inclusive jurídico e LGPD/encarregado), mas a ativação aguarda gatilho comercial e decisão do Samuel. Não se presume papel jurídico formal ativo nem encarregado (DPO) nomeado.
3. Os textos são minutas técnicas preliminares conferidas contra o checklist por projeto da VTX-031 e contra os papéis preparados na VTX-083 (pré-revisão interna abaixo); não são manifestação de profissional jurídico nem substituem revisão por advogado.
4. Bases legais, papéis de controlador/operador, retenção, fornecedores, regiões, transferências, contato do encarregado e cláusulas finais estão [A CONFIRMAR] quando não há evidência.
5. O piloto permanece sem dados pessoais reais. Não usar os textos para iniciar coleta, importação, compartilhamento ou tratamento.
6. Publicação, entrada em vigor, assinatura, comunicação externa e execução do piloto não são autorizadas por este PR. Exigem decisão expressa do Samuel e revisão por advogado.

## Contexto documentado
Projeto de nome provisório plataforma-projetos: SaaS de colaboração e versionamento BIM/IFC para projetistas. A IA é descrita como “Assistente de Modelagem e Extração de Dados”; o projetista responde pelo projeto e pelas decisões técnicas. Arquivos e metadados são tratados como dados pessoais quando relacionados a pessoa natural identificada ou identificável.

A implementação e operação real, fornecedores e fluxos ainda não estão comprovados. O mapa separa o que é intenção do PRD do que está conectado: conexoes.yaml declara conexoes: [].

## Pré-revisão interna pós-VTX-031/VTX-083 (17/12/2026)

Conferência executável sem Samuel, advogado ou dado real: cada item do
checklist por projeto da VTX-031 (`knowledge/seguranca/lgpd-compliance.md`,
seção 4) e das saídas do papel LGPD/encarregado da VTX-083
(`knowledge/papeis/administrativos/lgpd-encarregado.md`) foi classificado
contra este pacote. Item preparado não significa controle implantado nem
conformidade declarada.

| Item do checklist | Estado neste pacote | Dono do restante |
|---|---|---|
| Tabela de dados: categoria, titular, finalidade, base legal, compartilhamento, retenção | Preparada no mapa de dados; base legal e retenção `[A CONFIRMAR]` por categoria | Samuel (A2) com advogado |
| Dado sensível, criança/adolescente ou IA marcados; RIPD se alto risco | Marcados no mapa (sensível incidental, criança fora do escopo conhecido, IA nomeada); necessidade de RIPD a avaliar | Advogado/Samuel |
| Papéis por escrito: controlador, operadores, encarregado e canal | Não formalizados; nenhum nome presumido | Samuel designa; advogado valida |
| Isolamento entre organizações e teste com dois usuários | Requisito registrado nas minutas; implementação não comprovada neste pacote | Produto (piloto), com evidência técnica |
| Segredos só no servidor, varredura no CI, dev só com sintético | Regra registrada; sem dado real autorizado neste escopo | Produto/operação |
| Logs, prompts e evals sem dado pessoal; auditoria por ID | Requisito registrado no mapa e na política; coleta real não confirmada | Produto/operação |
| Exportar dados e excluir conta, com propagação a operadores | Direitos listados na política; canal e funcionalidades não demonstrados | Produto + Samuel (canal) |
| Expurgo por retenção com teste; log de acesso por 6 meses | Prazos `[A CONFIRMAR]`; prazo legal do log de acesso citado no guia VTX-031, sem promessa na minuta | Samuel (A2) com advogado; produto testa |
| Fornecedores com país e mecanismo de transferência | Nenhum confirmado (`conexoes: []`); tabela de compartilhamentos só com `[A CONFIRMAR]` | Samuel (A2) na seleção; advogado no instrumento |
| LLM: minimização, sem treino, retenção conhecida | Exigências registradas; provedor não selecionado nem confirmado | Samuel (A2); contrato do provedor |
| Plano de incidente: risco, aviso, prazo e registro | Requisitos registrados; responsáveis, canal e runbook não formalizados | Samuel com jurídico; operação executa |
| Decisões jurídicas pedidas ao Samuel (A2) com evidência | Pendentes e nomeadas neste pacote; nenhuma executada aqui | Samuel |

Saídas do papel LGPD/encarregado (VTX-083) contra este pacote: o
mapa/inventário de dados existe como inventário de desenho (não conferido
contra implementação real); a minuta de resposta ao titular ainda não
existe (direitos listados na política, canal e fluxo pendentes, dono
Samuel com o papel ativado); o registro de incidente está só como
requisitos (responsáveis, canal e runbook pendentes); e os achados para o produto
são os restantes nomeados na tabela acima, cada um como decisão ou
tarefa nomeada, sem correção silenciosa de política. Nenhuma saída declara
conformidade nem encarregado autodeclarado.

Restante que bloqueia adoção/publicação, sem atalho: gatilho comercial e
ativação da VTX-083, designação de encarregado e canal, bases legais e
retenção por categoria, fornecedores/regiões/instrumentos, conferência do
inventário contra a implementação real, revisão por advogado e aprovação
expressa do Samuel. Até lá, minutas não vigentes e piloto sem dado pessoal
real.

## Portão executável contra ativação contraditória (19/12/2026)

O contrato `tests/test_vtx160_documentos_juridicos.py` recusa, de forma
fail-closed, qualquer afirmação neste pacote que contradiga o estado de
minuta: nenhuma cláusula pode afirmar publicação, vigência, aprovação do
Samuel ou de advogado, encarregado nomeado, fornecedor confirmado, coleta
ou tratamento de dado real, conformidade declarada, base legal ou retenção
definida, contrato assinado, piloto em operação ou VTX-083 ativada enquanto
os portões acima seguem pendentes. Item de checklist desmarcado e cláusula
negada ou pendente continuam sendo prosa de portão legítima. Fechar qualquer
desses itens exige a evidência e a decisão nomeadas acima, nunca só trocar o
texto da minuta. Pendência ou negação citada depois de uma afirmação de ativação não a
esconde do contrato; só nega a afirmação que ela alcança.
