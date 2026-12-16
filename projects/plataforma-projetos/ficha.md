# Ficha do projeto — plataforma-projetos (VTX-050)

Saída da triagem (guia VTX-066, seção 5), preenchida na VTX-050. Fica em
`.md` com o YAML em bloco porque `projects/plataforma-projetos/` é legado
do core e, pela política de isolamento (VTX-175), só aceita documentação
(`.md`) e diagrama. A classificação ficou firme com a aprovação do
escopo pelo Samuel em 2026-12-16 20:39 (America/Sao_Paulo), opção A da
seção 10 do PRD, decisão A2-2026-009 (guia de triagem, passo 6; fluxo
SaaS VTX-067, etapa 1 cumprida). A aprovação não autoriza custo,
publicação, dado real nem a execução do piloto (VTX-051 segue
`aguardando` as capacidades F13 centrais, não despachada).

```yaml
# Ficha do projeto — saída da triagem (VTX-066, seção 5), preenchida na VTX-050.
# Classificação firme: escopo aprovado pelo Samuel em 2026-12-16
# (A2-2026-009; guia de triagem, passo 6; fluxo SaaS VTX-067, etapa 1).
projeto: "plataforma-projetos"
pedido: "Plataforma web onde projetistas de engenharia/arquitetura trabalham com modelos BIM/IFC, colaboram e versionam o modelo, com ferramentas de IA da Tekto (briefing de 31/10/2026; entrevista VTX-084)."
objetivo_negocio: "Validar, como projeto piloto da VTX, uma plataforma SaaS de projetos de engenharia/arquitetura (ambiente BIM/IFC flexível, colaboração e versionamento do modelo) construída pelos agentes da VTX."
usuario_principal: "Projetista de engenharia/arquitetura que produz e revisa modelos IFC em equipe."
tipo_principal: "sistema-web-saas"
modulos: ["agente-ia"]
incerteza: {requisitos: "media", tecnologia: "alta"}
restricoes:
  prazo: ""
  orcamento: "sem custo novo sem decisão do Samuel; só ferramentas grátis/open-source com licença confirmada e pin"
  stack_obrigatoria: ""
integracoes: ["tek-calc via MCP (consumo, sem cópia)", "provedor de LLM via harness VTX-148 (escolha real é A2)"]
codigo_existente: false
riscos_escalonar: ["LGPD (contas e dados de usuários)", "pagamento (assinaturas/planos)", "custo recorrente (hospedagem/armazenamento)"]
duvidas_para_samuel:
  - "Confirmar o nome definitivo do projeto (hoje provisório: plataforma-projetos)."
```
