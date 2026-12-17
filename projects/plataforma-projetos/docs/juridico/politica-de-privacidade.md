# Política de privacidade — minuta de trabalho

> **RASCUNHO NÃO APROVADO · NÃO VIGENTE · NÃO PUBLICAR.**
> Versão 0.1 · 17/12/2026 · plataforma-projetos (nome provisório).
> Minuta preliminar, não parecer jurídico. Revisão pelo papel jurídico (VTX-083) e advogado; publicação depende de aprovação expressa do Samuel.

## 1. Quem trata os dados
Controlador do serviço, CNPJ, endereço e canal de privacidade: [A CONFIRMAR].
Papel da VTX e eventual relação de operador: [A CONFIRMAR] em contrato e instruções documentadas.
Encarregado (DPO) e contato público: [A CONFIRMAR — não nomeado neste documento].
Não presumir que VTX, Tekto ou fornecedor seja controlador, operador conjunto ou suboperador sem análise do fluxo e instrumento jurídico.

## 2. A quem se destinaria
Usuários projetistas, profissionais convidados, administradores de organizações e pessoas cujos dados apareçam em arquivos, modelos, comentários ou registros. Dados de terceiros devem ser minimizados e enviados apenas com autorização e fundamento válidos. Tratamento de dados de crianças/adolescentes não integra o escopo conhecido: [A CONFIRMAR / não habilitado].

## 3. Dados e finalidades
O inventário preliminar está no mapa de dados. Categorias possíveis: cadastro/autenticação, organização e colaboração, arquivos BIM/IFC e metadados, comentários, histórico de versões, registros técnicos e conteúdo fornecido ao Assistente de Modelagem e Extração de Dados.

Finalidades pretendidas: autenticar e administrar acesso; organizar projetos e colaboração; armazenar e versionar arquivos; executar validações e extrações solicitadas; manter segurança e auditoria; atender solicitações do titular. Dado efetivamente coletado e base legal por finalidade: [A CONFIRMAR] antes de coleta real.

## 4. Bases legais
Não se escolhe base legal por conveniência nem se presume consentimento. Base aplicável por finalidade e categoria: [A CONFIRMAR] pelo controlador com revisão jurídica, considerando hipóteses dos arts. 7º e 11 da LGPD. Dados sensíveis eventualmente presentes em arquivos exigem análise específica; não são finalidade declarada.

## 5. Compartilhamento e operadores
Nenhum fornecedor de autenticação, hospedagem, armazenamento, observabilidade, e-mail, pagamento ou IA está confirmado como conexão operacional; conexoes.yaml está vazio. Fornecedor, entidade, finalidade, país/região, suboperador, DPA e mecanismo de transferência: [A CONFIRMAR] antes de habilitar o serviço ou inserir dados reais.

A integração Tekto é descrita no PRD como consumo por interface, mas endpoints, dados enviados e condições contratuais precisam ser inventariados. Não afirmar envio ou ausência de envio sem evidência técnica.

## 6. Transferência internacional
Países, regiões de processamento/armazenamento, acessos remotos e mecanismos jurídicos: [A CONFIRMAR]. Não presumir hospedagem no Brasil, região, adequação ou cláusulas contratuais.

## 7. Retenção e eliminação
Prazo por categoria, rotina de expurgo, backups, cópias de segurança, registros de acesso e exceções legais: [A CONFIRMAR]. Não prometer eliminação imediata ou prazo específico sem validação dos fornecedores e implementação testada. Distinguir retenção de registros técnicos da retenção de arquivos.

## 8. Direitos dos titulares e canal
Canal para confirmação, acesso, correção, anonimização, bloqueio, eliminação, portabilidade quando aplicável, informação sobre compartilhamento e revogação: [A CONFIRMAR]. Responsável, fluxo de identidade, prazos operacionais e mecanismos no produto devem ser definidos e testados.

## 9. Segurança e incidentes
Requisitos de projeto incluem controle de acesso por organização, isolamento entre organizações, minimização, proteção de credenciais, logs sem conteúdo sensível, backups e tratamento de incidentes. Implementação efetiva e evidências: [A CONFIRMAR]; esta minuta não certifica controles implantados.

Canal de incidente, responsáveis, avaliação, comunicação ao controlador e aos titulares/ANPD quando aplicável: [A CONFIRMAR], alinhado ao plano operacional e aos prazos legais vigentes.

## 10. Decisões automatizadas e IA
A plataforma pode oferecer o “Assistente de Modelagem e Extração de Dados”. O assistente não substitui o projetista nem toma decisão técnica final. Dados enviados ao modelo, provedor, região, retenção, uso para treinamento, versões e revisão humana: [A CONFIRMAR]. Até validação técnica e jurídica, não enviar arquivos reais, dados pessoais ou confidenciais a modelos.

## 11. Alterações
Versão, vigência, histórico, meio de comunicação e nova manifestação quando necessária: [A CONFIRMAR]. Este rascunho não está vigente e não deve ser exibido como aviso de privacidade.

## Checklist bloqueante para liberação
- [x] VTX-031 concluída com evidência (PR #650); checklist por projeto conferido contra este pacote na pré-revisão interna do README. Não é parecer jurídico.
- [ ] VTX-083 ativada (preparação entregue, parcial nomeada); papel jurídico ativo e encarregado definidos, sem presumir nomeação.
- [ ] Controlador, operadores, suboperadores e instruções documentados.
- [ ] Inventário conferido contra implementação e fornecedores reais.
- [ ] Finalidade e base legal definidas por categoria.
- [ ] Retenção, expurgo e backups definidos e testados.
- [ ] Transferência internacional e instrumentos conferidos.
- [ ] Direitos dos titulares e canal operacionais.
- [ ] Segurança e resposta a incidentes verificadas.
- [ ] Revisão por advogado e aprovação expressa do Samuel.
- [ ] Só então preparar versão final para publicação em tarefa autorizada separada.
