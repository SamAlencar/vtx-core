# VTX-160 — minutas jurídicas e mapa de dados (17/12/2026)

## Entrega
Pacote preliminar em projects/plataforma-projetos/docs/juridico/: minuta de termos de uso, minuta de política de privacidade, inventário preliminar / mapa de dados e README com estado, limites, portões e critérios de liberação.

A IA está nomeada como **“Assistente de Modelagem e Extração de Dados”**. Os documentos dizem que o projetista responde pelo projeto e pelas decisões técnicas. Arquivos BIM/IFC, metadados, comentários e histórico são tratados como dados pessoais quando relacionados a pessoa identificada ou identificável.

## Aceite versus evidência
| Critério | Evidência |
|---|---|
| Termos de uso | termos-de-uso.md, minuta com campos desconhecidos marcados |
| Política de privacidade | politica-de-privacidade.md, sem inventar base legal, fornecedor, DPO ou retenção |
| Mapa de dados | mapa-de-dados.md, categorias, titulares, finalidades, destinos, retenção e estados |
| Nome e limite da IA | Presente nas duas minutas |
| Responsabilidade do projetista | Expressa nos termos |
| Arquivos tratados como dados pessoais | Regra expressa no pacote e mapa |
| Encarregado (DPO) | Campo pendente; não foi nomeado |
| Rascunho jurídico | Minuta técnica preliminar; revisão do papel jurídico pendente |
| Publicação | Nenhuma publicação ou entrada em vigor executada |

## Dependências e parcial nomeada
- VTX-031 — LGPD e compliance: backlog mestre ainda a fazer. O guia knowledge/seguranca/lgpd-compliance.md foi consultado e reaproveitado como referência técnica, mas não declarado concluído nem parecer jurídico.
- VTX-083 — papéis administrativos (jurídico/LGPD): backlog mestre aguardando gatilho comercial. Papel jurídico formal ainda não disponível; este pacote não finge ter sido produzido ou aprovado por profissional jurídico.
- Dono dos próximos passos: Samuel — decidir o gatilho comercial/execução das dependências e, em etapa posterior, designar/revisar responsáveis e aprovar eventual publicação. Advogado deve revisar antes de adoção.
- Não autorizado/não realizado: publicar, colocar em vigor, assinar, comunicar usuários, habilitar coleta, importar ou processar dados reais, contratar fornecedor ou iniciar piloto.
- Estado da tarefa: parcial nomeada; status no backlog mestre (`aguardando`) e ROADMAP permanecem inalterados (só a nota do mestre registra o incremento). Regeneração futura somente por scripts/gerar_roadmap.py após mudança legítima de status.

## Reuso declarado
- knowledge/seguranca/lgpd-compliance.md — reaproveitado para conceitos LGPD, papéis, bases legais como decisão, retenção, direitos, segurança, incidentes, transferência e IA.
- knowledge/processos/governanca-e-aprovacoes.md — reaproveitado para A2 de dados pessoais, jurídico e publicação.
- projects/plataforma-projetos/docs/produto/PRD.md — reaproveitado para finalidade, público, escopo e limites da aprovação.
- projects/plataforma-projetos/ficha.md — reaproveitado para perfil e finalidade.
- projects/plataforma-projetos/conexoes.yaml — consultado; declara conexoes: [], nenhum fornecedor afirmado como conectado.
- projects/plataforma-projetos/docs/lacunas-vtx.md — consultado para dependências.
- backlog/projeto.yaml e backlog/2026-12-16.yaml — consultados para aceite, estado e governança.
- AGENTS.md, agents/dev-backend.md, knowledge/processos/fluxo-entre-agentes.md e registro/frequencia-acesso/README.md — consultados para papel, separação autor/revisor, DoR/DoD e frequência.

## Testes
tests/test_vtx160_documentos_juridicos.py verifica marcação não publicável, nome/limites da IA, responsabilidade do projetista, inventário sem fornecedor/DPO inventados, campos pendentes e portões de revisão/aprovação. CI será evidência automatizada; teste documental não substitui revisão jurídica nem validação da implementação.

## Frequência
Registro declarado em registro/frequencia-acesso/2026-12.jsonl (sem dado pessoal, segredo, URL ou texto de prompt). Não inferir leituras não realizadas.

## Limites
Este pacote é minuta e inventário de desenho. Não atesta conformidade legal, implantação de controles, existência de fornecedores, nomeação de DPO, bases legais, retenção, transferência ou operação do produto. Revisor independente corrigiu o CI vermelho inicial (ordem de imports do teste contratual e classificação das quatro minutas no manifesto VTX-187 como interno-aguardando-destino-privado, sem copiar nada para destino público), sincronizou com a main vigente e registrou diário/mestre mantendo VTX-160 `aguardando` as dependências.
