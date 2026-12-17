# Mapa de dados — inventário preliminar do piloto

> **INVENTÁRIO DE DESENHO — NÃO PUBLICADO, NÃO VIGENTE E NÃO PROVA DE TRATAMENTO REAL.**
> VTX-160 · 17/12/2026. Dados reais não autorizados. Arquivos BIM/IFC e metadados são tratados como dados pessoais quando relacionados a pessoa natural identificada ou identificável. Atualizar por inspeção da implementação antes do piloto.

## 1. Estado e método
- Projeto: plataforma-projetos, SaaS de colaboração e versionamento BIM/IFC.
- Escopo de produto: PRD aprovado (A2-2026-009); essa aprovação não autorizou publicação, custo, dados reais ou execução do piloto.
- Evidência de integração: projects/plataforma-projetos/conexoes.yaml declara conexoes: []. Não há fornecedor conectado declarado nesse artefato.
- Linhas abaixo são categorias previstas ou possíveis, não confirmação de tabelas, endpoints, coleta, armazenamento ou compartilhamento implantados.
- “Previsto” = requisito descrito no PRD; “possível” = conteúdo incidental; “não confirmado” = fluxo técnico, fornecedor ou retenção sem evidência.

## 2. Inventário por categoria

| Categoria / exemplo | Titular potencial | Finalidade prevista | Base legal | Destino / acesso | Retenção | Estado |
|---|---|---|---|---|---|---|
| Identificação e conta: nome, e-mail, identificador de autenticação | Projetista, convidado, administrador | Cadastro, autenticação e acesso | [A CONFIRMAR] | Organização/conta; provedor [A CONFIRMAR] | [A CONFIRMAR] | Previsto no modelo SaaS; implementação não confirmada |
| Organização, vínculo, papel, convite e auditoria | Usuários e representantes | Isolamento por organização, colaboração e autorização | [A CONFIRMAR] | Membros autorizados; identidade [A CONFIRMAR] | [A CONFIRMAR] | Previsto; detalhes não confirmados |
| Arquivos BIM/IFC e anexos | Autor, projetista, cliente, pessoas citadas | Upload, validação, visualização, extração, versionamento | [A CONFIRMAR] | Projeto e usuários autorizados; armazenamento [A CONFIRMAR] | [A CONFIRMAR] | Previsto; arquivos reais não autorizados |
| Metadados: autor, GlobalId, propriedades, nomes, disciplinas e datas | Autores e pessoas identificáveis | Indexação, diff, pesquisa e rastreabilidade | [A CONFIRMAR] | Processamento e membros autorizados | [A CONFIRMAR] | Previsto/possível; persistência não confirmada |
| Comentários, tópicos BCF e menções | Autores, revisores e pessoas mencionadas | Revisão colaborativa e histórico | [A CONFIRMAR] | Membros autorizados do projeto | [A CONFIRMAR] | Previsto no PRD; implementação não confirmada |
| Versões, alterações, autoria e aprovações | Usuários e autores | Histórico, auditoria e recuperação | [A CONFIRMAR] | Projeto e administradores autorizados | [A CONFIRMAR] | Previsto; granularidade não confirmada |
| Pedidos ao Assistente, prompts, arquivos/trechos e resultados | Usuário e pessoas representadas | Extração e assistência à modelagem | [A CONFIRMAR] | Harness e provedor de IA [A CONFIRMAR] | [A CONFIRMAR] | Capacidade prevista; provedor/fluxo não confirmados |
| Logs técnicos, IP, sessão e eventos de erro | Usuários e dispositivos | Segurança, diagnóstico e prevenção de abuso | [A CONFIRMAR] | Infraestrutura/observabilidade [A CONFIRMAR] | [A CONFIRMAR] | Necessidade provável; coleta real não confirmada |
| Dados de cobrança, cartão ou fiscais | Titular e representante | Cobrança/gestão de plano, se ativadas | [A CONFIRMAR] | Gateway/sistema financeiro [A CONFIRMAR] | [A CONFIRMAR] | Não confirmado; não coletar neste escopo |

## 3. Dados sensíveis e conteúdo de terceiros
O serviço não tem finalidade declarada de tratar dados sensíveis. Arquivos IFC, anexos, comentários e prompts podem, incidentalmente, conter dados pessoais, dados profissionais confidenciais ou dados sensíveis. O remetente deve minimizar e verificar o conteúdo. Não usar dados reais em testes, demonstrações, prompts ou fixtures.

Se houver dado sensível, dado de criança/adolescente, segredo profissional ou conteúdo de terceiro, interromper o teste e escalar para avaliação específica; não inferir base legal nem habilitar processamento.

## 4. Fluxo lógico previsto (não confirmado tecnicamente)
1. Usuário autenticado seleciona organização e projeto.
2. Usuário envia arquivo BIM/IFC e metadados.
3. Plataforma valida, preserva original e gera metadados/versões conforme implementação a confirmar.
4. Usuário solicita análise ao Assistente; conteúdo enviado ao harness/provedor e retenção dependem de decisão pendente.
5. Resultado é apresentado para conferência e decisão explícita do projetista.
6. Eventos de acesso, alterações e falhas podem gerar registros técnicos; conteúdo e retenção devem ser minimizados.

Fluxo hipotético derivado do PRD, não evidência de passos operacionais.

## 5. Compartilhamentos e transferências

| Destinatário / operador | Dados | País/região | Instrumento / mecanismo | Estado |
|---|---|---|---|---|
| Provedor de identidade | Conta e autenticação | [A CONFIRMAR] | DPA e mecanismo [A CONFIRMAR] | Não selecionado/confirmado |
| Hospedagem e banco | Conta, organização, projetos, metadados | [A CONFIRMAR] | DPA e mecanismo [A CONFIRMAR] | Não selecionado/confirmado |
| Armazenamento | IFC e anexos | [A CONFIRMAR] | DPA e mecanismo [A CONFIRMAR] | Não selecionado/confirmado |
| Provedor de IA | Prompt, arquivos/trechos e saída | [A CONFIRMAR] | Não treino, retenção, DPA e mecanismo [A CONFIRMAR] | Não selecionado/confirmado |
| Observabilidade, e-mail e pagamento | Eventos, contato ou cobrança se ativados | [A CONFIRMAR] | DPA e mecanismo [A CONFIRMAR] | Não selecionado/confirmado |
| Tekto (interfaces previstas no PRD) | Pedido/resposta de ferramenta conforme contrato | [A CONFIRMAR] | Interface, instruções e instrumento [A CONFIRMAR] | Conexão não declarada |

## 6. Controles e decisões pendentes

| Tema | Estado conhecido | Evidência necessária |
|---|---|---|
| Controlador, operador e suboperadores | Não formalizados para este piloto | Revisão jurídica, contrato/instruções e VTX-083 |
| Encarregado e canal | Não nomeados neste pacote | Designação e contato aprovados |
| Base legal por finalidade | Não definida | Decisão do controlador com revisão jurídica |
| Retenção e backups | Não definida | Política por dado, capacidade do fornecedor e teste de expurgo |
| Região e transferência | Não confirmadas | Inventário de fornecedor/país e mecanismo |
| IA: treino, retenção, logs e região | Não confirmados | Contrato do provedor e evidência técnica; alinhar VTX-150 |
| Direitos do titular | Não demonstrados no produto | Fluxo de atendimento e funcionalidades testadas |
| Segurança e incidentes | Requisitos no guia VTX-031 (concluída, PR #650) conferidos na pré-revisão interna; execução não provada | Testes, runbook e responsabilidades |
| RIPD/alto risco | Necessidade a avaliar | Avaliação de risco e decisão jurídica |

## 7. Condições para transformar o mapa em registro de operações
- Inspecionar schema, migrações, APIs, logs, Storage, jobs e integrações da versão real.
- Substituir “previsto/possível” por evidência verificável e identificar categorias efetivamente tratadas.
- Confirmar finalidade, base legal, controlador, operador, suboperador e instruções.
- Definir retenção, eliminação, backups, transferências, segurança e direitos.
- Validar com papel jurídico e advogado; aprovar com Samuel antes de dado pessoal real ou piloto.
- Atualizar junto da implementação; nunca converter hipótese em afirmação pública sem prova.

## Referências internas
- projects/plataforma-projetos/ficha.md e docs/produto/PRD.md — finalidade e escopo.
- projects/plataforma-projetos/conexoes.yaml — conexões declaradas (vazio na revisão).
- knowledge/seguranca/lgpd-compliance.md (VTX-031, concluída com evidência no PR #650) — guia técnico, não parecer.
- knowledge/papeis/administrativos/lgpd-encarregado.md (VTX-083, preparação entregue; ativação aguardando gatilho comercial) — saídas do papel conferidas na pré-revisão interna do README, sem encarregado autodeclarado.
- knowledge/processos/governanca-e-aprovacoes.md — portões A2 de dados pessoais, jurídico e publicação.
