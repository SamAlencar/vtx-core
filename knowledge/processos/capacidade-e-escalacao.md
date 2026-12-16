# Matriz de capacidade e escalação

Nem todo agente tem a mesma janela de contexto ou o mesmo treino. A tarefa se adapta ao agente, não o contrário.

## Perfis

| Perfil | Contexto | Pode | Não pode sozinho |
|---|---|---|---|
| Pequeno | até ~32 mil tokens | tarefa única e delimitada, pacote de contexto fechado, edição localizada com teste | arquitetura, migração, segurança, revisão final |
| Médio | ~64 a 128 mil | tarefa completa com plano, vários arquivos, testes e diário | decisão A2, produção, credencial |
| Grande | acima de 128 mil | análise ampla, refatoração guiada, revisão | aprovar o próprio trabalho |

## Regras

- Comece pelo cartão de partida e pelo pacote de contexto da tarefa.
- Se o pacote não couber, divida a tarefa antes de começar e registre a divisão no backlog.
- Tarefa de segurança, permissão, credencial ou produção exige perfil médio ou maior e revisão independente.
- Quem produz não aprova, em qualquer perfil.

## Escalação

Escale para perfil maior ou para o Samuel quando: o critério de aceite não é verificável; duas tentativas falham pelo mesmo motivo; a mudança toca classe sensível; falta decisão A2; o contexto necessário passa do dobro do pacote.

Ao escalar, entregue: tarefa, ponto exato da trava, evidência do que foi tentado e a pergunta objetiva. Não entregue a conversa inteira.

## Tarefas reais classificadas

- **VTX-263 — cartão de partida:** pequeno; escopo fechado e verificação automática.
- **VTX-264 — pacote de contexto:** pequeno; pacote fechado e verificação automática.
- **VTX-266 — catálogo coringa:** médio; avalia licença, manutenção, segurança e compatibilidade.
- **VTX-267 — search-first:** médio; exige julgamento comparativo de licença e segurança.
- **VTX-252 — varredura de segredos no núcleo:** médio; segurança do histórico Git; exige revisão independente.
- **VTX-272 — memória de projeto:** médio; altera formato operacional, frescor e retomada da memória.
- **VTX-273 — supply chain:** médio; supply chain sensível; revisão independente obrigatória.
- **VTX-255 — verificação de clientes:** médio; exige inventário verificável e comparação somente-leitura entre múltiplos repositórios.
- **VTX-260 — auditoria periódica:** médio; cruza evidências, severidade, decisão e rastreabilidade de achados.
- **VTX-269 — verificação rápida:** médio; coordena verificações distintas por área e resume falhas sem ocultar evidência.
- **VTX-271 — matriz de capacidade:** médio; define critérios transversais e exige consistência entre documento, código e testes.
- **VTX-276 — versões por stack:** médio; concilia manifests, lockfiles e documentação oficial em ecossistemas diferentes.
- **VTX-300 — catálogo documental:** médio; curadoria de metadados e validação de referências sem inferência.
- **VTX-283 — onboarding (escopo da demonstração):** pequeno; exercício de onboarding delimitado, pacote fechado e verificação automática; não classifica as remediações das ressalvas.

A classificação da VTX-252 cobre somente o núcleo; projetos-piloto permanecem fora do escopo desta fila.
O `scripts/pacote_contexto.py` inclui o perfil explícito para essas tarefas no pacote gerado. Para uma tarefa ainda não classificada, o pacote declara isso sem inferir perfil a partir de `tamanho` P/M/G; a classificação deve ser registrada nesta matriz antes da execução. Segurança, permissão, credencial ou produção exige perfil médio ou maior e revisão independente.

## Matriz operacional de execução

Use a linha da tarefa como limite inicial, não como meta de produtividade. Os lotes são deliberadamente pequenos para facilitar revisão e rollback. "Contexto mínimo" significa o conjunto que precisa estar disponível antes da primeira alteração; evidências adicionais são abertas sob demanda.

| Tarefa | Contexto mínimo | Ferramentas e evidências | Lote máximo inicial | Decompor ou escalar quando |
|---|---|---|---|---|
| VTX-263 | cartão de partida, critério de aceite e teste-alvo | arquivos do cartão, teste unitário e CI | 1 artefato | mudar contrato compartilhado ou exigir decisão A2 |
| VTX-264 | tarefa do backlog, dependências, papel e orçamento de contexto | backlog, roteamento, pacote gerado e testes | 1 tarefa por pacote | pacote exceder limite ou depender de dado externo |
| VTX-266 | schema do catálogo, licença, pin, risco e fonte original | catálogo, documentação oficial, testes de schema | até 5 recursos por lote | licença incerta, dependência nova ou promoção sem evidência |
| VTX-267 | protocolo, catálogo adotado, stack e necessidade concreta | template local, documentação oficial e relatório de decisão | até 3 candidatos por busca | licença ambígua, credencial, custo ou escrita externa |
| VTX-252 | escopo exato do repositório, histórico completo e política de segredo | Gitleaks, logs de CI e evidência de commit | 1 repositório por execução | possível segredo real; interromper e escalar para rotação A2 |
| VTX-272 | contrato de memória, schema, origem e regra de frescor | modelos, validador, bootstrap e testes | 1 fluxo de checkpoint por lote | conflito de autoria, dado sensível ou retomada não demonstrada |
| VTX-273 | manifesto, lockfiles, fontes e política de supply chain | scanner já adotado, manifests e CI | 1 cadeia de dependências | vulnerabilidade crítica, licença ou mudança de fornecedor |
| VTX-255 | manifesto de clientes validado, lista de arquivos geridos e versão de template | sincronizador em modo somente-leitura, manifesto e relatório | até 10 entradas de manifesto por lote | cliente ausente, caminho ambíguo ou qualquer necessidade de escrita |
| VTX-260 | escopo de auditoria, checklist, histórico de achados e critérios de severidade | leitura do repositório, validadores e referências de PR | 1 subsistema ou até 5 achados | evidência insuficiente, conflito de responsabilidade ou achado de segurança |
| VTX-269 | diff por área, scripts disponíveis e comandos documentados | Git, scripts locais, testes e saída estruturada | 1 área por execução | área desconhecida, comando destrutivo ou falha sem diagnóstico |
| VTX-271 | backlog, matriz atual, mapa de perfis e testes do pacote | documentação, pacote_contexto.py e unittest | 1 grupo de até 6 tarefas | perfil contraditório, limite não sustentado ou regra transversal sensível |
| VTX-276 | stack-alvo, manifests, lockfiles e fontes oficiais | manifests, lockfiles, docs oficiais e testes de consistência | 1 stack por lote | versão sem fonte, conflito de lockfile ou alteração de dependência |
| VTX-300 | documento, metadados existentes, referências e critério de maturidade | catálogo YAML, validador, links e evidência documental | até 5 documentos por lote | proprietário/data/maturidade sem evidência ou referência quebrada |
| VTX-283 | instruções de onboarding, tarefa designada, pacote e matriz de capacidade | pacote_contexto.py, leitura dos documentos e verificar_links.py | 1 exercício A0 somente-leitura | necessidade de escrita, decisão A2/A3 ou remediação fora do exercício |

### Pacote mínimo de contexto por risco

- **Baixo e localizado:** ID/aceite, arquivos-alvo, teste específico, regras da área e estado Git.
- **Médio ou transversal:** itens anteriores, dependências, contrato/API afetado, matriz aplicável, comandos de validação e plano de rollback.
- **Segurança, permissão, credencial ou produção:** pacote médio ou maior, escopo explícito, evidência de leitura, plano de contenção e revisão independente. Ações A2 aguardam aprovação do Samuel.

### Regra de encerramento de lote

Ao atingir o limite, pare, execute os testes definidos, registre arquivos/resultado/pendências e abra o próximo lote separadamente. Não aumente o lote apenas porque a janela de contexto comporta mais texto. Os limites acima são guardrails iniciais, revisáveis somente com evidência de execução.

## Validação e uso operacional

A classificação acima é verificada por `tests/test_pacote_contexto.py`: documento, código (`PERFIL_POR_TAREFA`) e tabela operacional têm exatamente as mesmas tarefas, sem duplicidade nem extra; a janela de cada perfil confere com a tabela de perfis; toda tarefa classificada existe no backlog mestre; segurança e supply chain nunca ficam abaixo de médio e exigem revisão independente; tarefa sem classificação não recebe perfil inferido do tamanho P/M/G. Pacotes reais gerados por `scripts/pacote_contexto.py` conferem o perfil explícito em tarefas pequenas (VTX-263, VTX-264) e médias (VTX-271, VTX-276, VTX-300), dentro do limite do pacote. VTX-255, VTX-260, VTX-267, VTX-269 e VTX-283, classificadas mas sem marcador de aceite nas notas do mestre, fazem o pacote falhar fechado até os donos restaurarem. Evidência e limites em `docs/evidencias/vtx-271-validacao-operacional-2026-12-15.md`. Os limites de lote seguem guardrails iniciais, não capacidade medida; tarefa nova só executa depois de classificada aqui ou com escalação registrada.
