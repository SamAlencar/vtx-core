# Proposta de decisões pendentes — VTX-273

**Status: proposta para discussão; nenhuma decisão aprovada.**  
**Escopo:** supply chain do repositório `SamAlencar/vtx-core`.  
**Base técnica observada:** workflow `.github/workflows/supply-chain.yml`, OSV-Scanner Action v2.7.1 referenciada pelo commit `32d3cd482bdadfb38b186c0ad1b031902d55d932`, SBOM CycloneDX 1.6 e artefato com retenção de 30 dias.

Este documento registra as decisões que faltam para completar a VTX-273. Não altera o workflow, não cria allowlist, não gera NOTICE, não escolhe imagem/digest e não autoriza adoção, distribuição ou custo. Valores e alternativas abaixo são pontos de análise, não recomendações nem aprovações.

## 1. Política de licenças SPDX — DECISÃO PENDENTE

**Problema:** o SBOM informa componentes/metadados de licença, mas o catálogo atual não contém uma política aprovada que cubra todas as dependências diretas e transitivas. Não é seguro inferir compatibilidade, especialmente quando a licença está ausente, ambígua, customizada ou representada por expressão SPDX.

**Proposta para decisão:**
- Definir se a política será uma allowlist explícita de identificadores/expressões SPDX, uma matriz por contexto de uso (desenvolvimento, distribuição interna, distribuição a clientes), ou outro mecanismo documentado.
- Definir o tratamento de licença desconhecida/ausente, expressão SPDX não reconhecida, exceções e dependência transitiva.
- Definir responsável, evidência exigida, validade/revisão e como registrar exceções sem transformar exceção em regra geral.

**Critérios mínimos antes de implementar:** inventário real dos componentes do SBOM; fonte de licença por componente; interpretação das expressões SPDX; análise do contexto de redistribuição; teste cobrindo permitido, proibido, desconhecido e exceção.

**Não decidido:** nenhum identificador SPDX está aprovado por este PR. Não assumir MIT, Apache-2.0, BSD ou qualquer outra licença como universalmente permitida.

## 2. NOTICE e atribuições — DECISÃO PENDENTE

**Problema:** SBOM não substitui avisos de copyright, licença e atribuição exigidos pelas dependências. Ainda não há conjunto de avisos consolidado com proveniência verificável.

**Proposta para decisão:**
- Escolher o formato/local de distribuição dos avisos (por exemplo, NOTICE agregado na raiz, diretório de avisos por componente ou mecanismo equivalente).
- Determinar se a fonte autoritativa será o arquivo de licença/copyright do pacote na versão resolvida, metadados do registry, ou ambos com precedência explícita.
- Definir como preservar texto integral, autoria, URLs, versão, hash/origem e eventuais avisos de terceiros; evitar gerar atribuições a partir apenas de nomes de pacotes.
- Definir comportamento fail-closed para aviso obrigatório ausente ou origem conflitante.

**Critérios mínimos antes de implementar:** relação pacote-versão-origem; cópia verificável da licença/NOTICE de cada dependência que exige atribuição; rastreabilidade para o lockfile/SBOM; validação de cobertura e de duplicatas.

**Não decidido:** nenhum texto de NOTICE, titular, copyright ou atribuição é aprovado ou criado por este PR. Não gerar NOTICE vazio nem atribuições presumidas.

## 3. Imagem do scanner fixada por digest — DECISÃO PENDENTE

**Problema:** a referência da Action está fixada em SHA completo, mas o `action.yml` upstream pode executar imagem Docker referenciada por tag. Fixar o commit da Action não fixa, por si só, a imagem que ela baixa/executa.

**Proposta para decisão:**
- Inspecionar o `action.yml` e os Dockerfiles da revisão exata da Action utilizada.
- Se houver imagem OCI externa, identificar registry, repositório, plataforma(s) e digest publicado verificável; avaliar suporte a multi-arch e política de atualização.
- Decidir se será mantida a Action upstream com digest imutável, adotada outra integração oficial, ou construída imagem interna reproduzível. Qualquer troca de fornecedor/ferramenta requer avaliação própria.
- Documentar procedimento de atualização do digest e teste que falhe quando houver referência mutável.

**Critérios mínimos antes de implementar:** evidência do digest consultado no registry de origem, correspondência com a imagem/release esperada, arquitetura coberta, revisão de integridade e teste do gate. Se não existir digest verificável, manter pendente e não inventar valor.

**Não decidido:** nenhum digest, imagem, fornecedor alternativo ou atualização do scanner está aprovado por este PR. A referência atual da Action permanece inalterada.

## 4. Limite de cobertura de repositórios

A entrega técnica atual cobre os lockfiles presentes no `vtx-core`. A VTX-255 registrou inventário operacional vazio válido; não há repositório de cliente gerado e registrado no inventário autorizado neste escopo. A cobertura futura deve ser incorporada quando houver repositórios reais e inventário privado validado, sem varrer repositórios por suposição nem expor dados de clientes.

## 5. Sequência proposta após decisão

1. Registrar as decisões explícitas e suas evidências, sem preencher lacunas por inferência.
2. Implementar a política SPDX e seus testes fail-closed.
3. Consolidar NOTICE com proveniência por dependência e teste de cobertura.
4. Resolver o pin imutável do runtime do scanner e adicionar teste de contrato.
5. Executar CI real; registrar resultado e artefatos da HEAD exata.
6. Atualizar backlog/evidências e solicitar revisão independente. A conclusão da VTX-273 não decorre apenas da aprovação deste documento.

## 6. Registro de aprovação

| Tema | Estado |
|---|---|
| Allowlist/política SPDX | **PENDENTE — nenhuma licença aprovada** |
| NOTICE/atribuições | **PENDENTE — nenhum aviso aprovado** |
| Digest da imagem do scanner | **PENDENTE — nenhum digest aprovado** |
| Alteração de ferramenta/fornecedor | **NÃO AUTORIZADA por este documento** |
| A2, publicação, distribuição ou custo | **Não solicitado nem autorizado** |

Este PR é exclusivamente uma proposta de registro e discussão. Não altera decisões, não solicita aprovação automática e não declara a VTX-273 concluída.
