# Runbook de incidentes do núcleo VTX e do painel

## 1. Objetivo e limites

Procedimento para identificação, triagem, contenção, escalação, recuperação, comunicação,
encerramento e aprendizado de incidentes que afetem o núcleo VTX, o painel central ou
ferramentas de desenvolvimento essenciais.

Este documento não declara plantão, monitoramento contínuo, alertas, cópias externas ou
metas de serviço ativos. O painel é uma superfície pública que consome campos sanitizados
do backlog; não é fonte para segredos, dados de clientes ou aprovações.

**Segurança:** interrompa a ação que amplia o impacto; preserve evidência mínima; nunca
registre segredos, tokens, senhas, dados pessoais, conteúdo de clientes, URLs privadas,
payloads ou logs brutos. Não compartilhe contas pessoais, use credencial alternativa não
aprovada, desabilite verificações ou faça alteração administrativa improvisada.

## 2. Papéis e responsabilidade

- **Responsável pelo incidente (RI):** primeiro operador/agente que detecta ou recebe o
  alerta. Abre o registro, mantém a linha do tempo e coordena a triagem até transferir
  explicitamente a responsabilidade.
- **Responsável técnico:** papel que opera o componente afetado. DevOps/SRE responde por
  CI, automação, repositório e publicação do painel; o mantenedor da área responde por
  falhas específicas. Atua somente dentro das permissões existentes.
- **Samuel:** autoridade humana para decisões A2 e comunicação externa. Escalar quando
  houver cliente/usuário afetado, suspeita de dado pessoal ou segredo comprometido, custo,
  indisponibilidade pública relevante, publicação, impacto jurídico, ação irreversível
  ou mudança de acesso/controle administrativo.
- **Revisor independente:** alterações de código exigem revisão na HEAD exata; produtor
  não aprova nem integra o próprio PR.

Quem detecta acumula temporariamente a coordenação se não houver outro RI disponível.
Registre o nome/papel efetivo e toda transferência; não se presume escala ou pessoa de
plantão.

## 3. Severidade e triagem

Classifique pelo maior impacto plausível confirmado, não apenas pelo componente ou duração.
Reavalie a severidade quando surgirem fatos novos.

| Nível | Critério | Conduta |
|---|---|---|
| **SEV-1 — crítico** | Segredo/credencial com suspeita de uso indevido; exposição confirmada/provável de dado pessoal ou cliente; conta/repositório comprometido; alteração destrutiva; painel público exibindo conteúdo não autorizado. | Conter imediatamente sem destruir evidência; escalar Samuel imediatamente; suspender ações não essenciais. |
| **SEV-2 — alto** | Núcleo/painel indisponível com impacto relevante; CI bloqueando entrega essencial; conta operacional bloqueada sem alternativa autorizada; risco de perda de integridade/continuidade. | Suspender mudanças não relacionadas; acionar responsável técnico e Samuel se houver impacto externo, custo ou mudança de acesso. |
| **SEV-3 — moderado** | Falha limitada, alternativa segura existente e sem evidência de exposição, perda de dados ou impacto externo relevante. | Diagnóstico controlado pelo responsável técnico; registrar impacto e contorno; escalar se crescer. |
| **SEV-4 — baixo** | Anomalia isolada, sem impacto observável em disponibilidade, integridade ou confidencialidade. | Registrar e corrigir no fluxo normal; promover severidade se surgirem evidências. |

### Triagem inicial

1. Registrar horário observado com fuso, origem do alerta, sintoma e ativo afetado.
2. Separar fatos confirmados, hipóteses e pontos ainda não verificados.
3. Avaliar confidencialidade, integridade, disponibilidade, alcance, duração e propagação;
   não fazer varredura invasiva nem acessar dados desnecessários.
4. Atribuir severidade provisória, RI e responsável técnico.
5. Diante de SEV-1/SEV-2 ou gatilho A2, conter e escalar; não esperar diagnóstico completo.

Não há tempos-alvo ou SLA definidos. Registre tempos observados de detecção, triagem,
contenção, recuperação e encerramento; não os apresente como metas aprovadas.

## 4. Fluxo comum

1. **Detectar/registrar:** criar registro pelo modelo da seção 8 com identificador não sensível.
2. **Conter:** aplicar a menor ação reversível que interrompa a propagação; preservar
   timestamps, IDs técnicos sanitizados e hashes.
3. **Escalar:** se a autoridade necessária não estiver disponível, manter o estado contido;
   não executar ação A2 por conta própria.
4. **Diagnosticar:** formular hipóteses testáveis, alterar uma variável por vez e registrar
   autor, horário, ação e resultado.
5. **Recuperar:** usar procedimento conhecido. Backup/restauração segue
   [Backup e restauração](backup-e-restauracao.md); credenciais seguem
   [Rotação e revogação de segredos](../seguranca/rotacao-de-segredos.md). Não presumir
   disponibilidade de cópia ou recuperação externa.
6. **Validar:** verificar critério do cenário, integridade, permissões e ausência de
   recorrência imediata. CI verde isolado não prova recuperação de serviços/dados externos.
7. **Comunicar:** atualizações internas ficam no registro. Comunicação a clientes,
   usuários, fornecedores, autoridades ou público depende de decisão do Samuel; agentes
   não enviam comunicação externa.
8. **Encerrar/aprender:** registrar impacto final, causa conhecida ou hipótese, evidências,
   tempos observados, pendências, responsáveis e prevenção. Não encerrar com risco ativo,
   validação pendente ou responsável indefinido.

## 5. Árvore de decisão e escalação

```text
Incidente detectado
  |
  +-- Suspeita de segredo/conta comprometida, dado pessoal exposto,
  |   ação destrutiva ou conteúdo público não autorizado?
  |       +-- Sim -> conter preservando evidência -> SEV-1 -> Samuel
  |       |          -> revogar/rotacionar por responsável autorizado -> validar
  |       +-- Não
  |
  +-- Núcleo/painel indisponível, CI essencial bloqueado ou conta bloqueada?
  |       +-- Sim -> SEV-2 provisória -> responsável técnico
  |       |          -> impacto externo/custo/acesso? escalar Samuel
  |       +-- Não
  |
  +-- Impacto limitado e alternativa segura existente?
  |       +-- Sim -> SEV-3/SEV-4 -> fluxo normal com registro
  |       +-- Não -> manter contenção e solicitar triagem humana
  |
  +-- Recuperação validada, risco encerrado e pendências atribuídas?
          +-- Não -> incidente permanece aberto
          +-- Sim -> encerrar, registrar tempos e criar prevenção no backlog
```

**Gatilhos A2:** custo/contratação; deploy/publicação; comunicação externa; acesso,
permissões ou identidade; tratamento de dados pessoais; ação irreversível; decisão
jurídica/estratégica. CI verde, aprovação de PR e este runbook não substituem aprovação.
Consulte [Governança e aprovações](../processos/governanca-e-aprovacoes.md) e
[Pontos de aprovação](../processos/pontos-de-aprovacao.md).

## 6. Cenários operacionais

### 6.1 Painel central parado ou desatualizado

- **Responsável:** RI abre registro; responsável técnico DevOps/SRE verifica workflow e
  cadeia de publicação do repositório painel-central.
- **Primeiro passo:** registrar URL pública, horário da última atualização observável e
  identificador do último commit público esperado; conferir estado do workflow e origem
  sanitizada do backlog, sem acessar segredos.
- **Contenção:** não publicar manualmente nem trocar token/permissões improvisadamente.
  Suspeita de exposição de conteúdo é SEV-1; solicitar contenção da publicação ao
  responsável autorizado.
- **Escalação:** Samuel se afetar usuários/cliente ou exigir mudança de token/permissão,
  custo, publicação manual ou comunicação externa.
- **Recuperação/encerramento:** workflow concluído com sucesso; atualização pública
  corresponde ao commit esperado; campos visíveis limitam-se aos campos sanitizados
  previstos; não há conteúdo não autorizado. Registrar horário de recuperação e defasagem.
  Se fonte ou workflow não puder ser validado, manter aberto.
- **Exemplo de registro sanitizado:** `incidente_id: INC-EXEMPLO-001; ativo: painel;
  severidade: SEV-3; resumo: "atualização pública defasada em relação ao commit
  esperado"; responsavel_incidente: RI; responsavel_tecnico: DevOps/SRE;
  tempos_observados: {triagem_segundos: null, recuperacao_segundos: null};
  evidencia_sanitizada: "ID público do workflow e hash do commit esperado"`.
  Exemplo fictício, sem segredo, dado pessoal ou URL privada.

### 6.2 CI quebrado ou não iniciado

- **Responsável:** RI registra PR/commit e check; DevOps/SRE analisa workflow e mantenedor
  da área analisa falha de código/teste.
- **Primeiro passo:** distinguir falha de execução, teste, limite/indisponibilidade do
  runner e workflow não disparado; registrar nome do check, run ID e mensagem sanitizada.
- **Contenção:** pausar integração do PR; não desabilitar checks, contornar branch policy,
  usar bypass de verificações ou habilitar auto-merge.
- **Escalação:** Samuel se exigir gasto/upgrade, mudança administrativa de permissões/regras,
  publicação ou afetar compromisso externo. Bloqueio isolado de PR fica com responsável técnico.
- **Recuperação/encerramento:** workflow volta a disparar e checks exigidos ficam verdes na
  HEAD exata; mudança de código exige revisão independente válida nessa HEAD. Registrar
  run IDs e causa. CI verde não autoriza deploy.
- **Exemplo de registro sanitizado:** `incidente_id: INC-EXEMPLO-002; ativo: ci;
  severidade: SEV-3; resumo: "check obrigatório vermelho em PR";
  responsavel_incidente: RI; responsavel_tecnico: DevOps/SRE;
  tempos_observados: {triagem_segundos: null, recuperacao_segundos: null};
  evidencia_sanitizada: "nome do check, run ID e HEAD pública"`.
  Exemplo fictício, sem segredo, dado pessoal ou log bruto.

### 6.3 Segredo vazado ou suspeita de comprometimento

- **Responsável:** RI classifica provisoriamente SEV-1; responsável pelo sistema/cofre ou
  titular autorizado executa revogação/rotação.
- **Primeiro passo:** não reproduzir, copiar, testar ou registrar o valor. Anotar apenas
  local de exposição, tipo genérico, intervalo temporal e IDs sanitizados; restringir
  acesso ao artefato sem apagar evidência necessária.
- **Contenção:** interromper uso e revogar/rotacionar pelo procedimento autorizado; verificar
  escopo e usos com logs disponíveis. Não compartilhar conta pessoal nem criar substituta
  sem aprovação.
- **Escalação:** Samuel imediatamente; aplicar fluxo de dados pessoais/cliente se houver
  possibilidade de acesso. Comunicação externa e custo/acesso são A2.
- **Recuperação/encerramento:** credencial antiga revogada, substituta provisionada por
  responsável autorizado, dependências atualizadas, teste mínimo sem revelar valores,
  escopo revisado e exposição removida/contida. Registrar timestamps e IDs de rotação,
  nunca o segredo. Sem confirmação de revogação/escopo, manter aberto e escalado.
- **Exemplo de registro sanitizado:** `incidente_id: INC-EXEMPLO-003; ativo: identidade;
  severidade: SEV-1; resumo: "suspeita de exposição de credencial em artefato";
  responsavel_incidente: RI; responsavel_tecnico: titular autorizado;
  escalacao: {samuel: solicitada, motivo: "suspeita de comprometimento"};
  evidencia_sanitizada: "tipo genérico, local e intervalo temporal, sem o valor"`.
  Exemplo fictício, sem segredo, dado pessoal ou valor de credencial.

### 6.4 Conta operacional bloqueada

- **Responsável:** RI registra serviço e função afetada; responsável técnico e titular
  autorizado verificam o fluxo oficial de recuperação.
- **Primeiro passo:** registrar erro/código sanitizado, horário, serviço e impacto; distinguir
  bloqueio, expiração, falha de autenticação e indisponibilidade. Evitar tentativas repetidas
  que ampliem o bloqueio.
- **Contenção:** suspender tarefa dependente e preservar estado. Não usar conta pessoal
  compartilhada, conta de terceiro, token antigo ou canal alternativo não aprovado.
- **Escalação:** Samuel se exigir mudança de identidade/permissão, contato com fornecedor,
  custo, cliente afetado ou acesso a dados. Sem autoridade, manter tarefa bloqueada.
- **Recuperação/encerramento:** titular autorizado recupera acesso pelo fluxo oficial;
  menor privilégio e MFA/política aplicável permanecem; operação mínima é validada sem
  expor credenciais; tarefa retoma com autorização adequada. Registrar identidade técnica
  de forma não sensível e resultado.
- **Exemplo de registro sanitizado:** `incidente_id: INC-EXEMPLO-004; ativo: identidade;
  severidade: SEV-2; resumo: "conta operacional sem acesso pelo fluxo oficial";
  responsavel_incidente: RI; responsavel_tecnico: titular autorizado;
  tempos_observados: {triagem_segundos: null, recuperacao_segundos: null};
  evidencia_sanitizada: "serviço, função afetada e código de erro sanitizado"`.
  Exemplo fictício, sem segredo, dado pessoal ou identificador de conta.

## 7. Comunicação, tempos e pós-incidente

- **Interna:** RI mantém impacto conhecido, severidade, ações concluídas, próxima ação,
  responsável e horário.
- **Externa:** somente Samuel ou pessoa explicitamente autorizada decide conteúdo,
  destinatário, canal e momento. Não especular causa, prometer prazo nem compartilhar
  dados, segredos, detalhes de segurança ou informações de outros clientes.
- **Tempos observados:** registrar detecção, triagem, início/fim de contenção, início/fim
  de recuperação e encerramento, sempre com fuso. Calcular somente com timestamps reais;
  ausência fica não medida, nunca estimada.
- **Pós-morte:** para SEV-1/SEV-2 e recorrência, registrar linha do tempo, impacto, causa
  raiz comprovada ou hipótese marcada, fatores contribuintes, controles eficazes/falhos
  e ações preventivas com responsável e prazo proposto. Análise sem culpados.
- **Backlog:** correções/prevenção viram tarefas com critério verificável. Não marcar
  concluído sem evidência de recuperação e revisão exigida.

## 8. Modelo de registro de incidente

Copie para o registro operacional privado apropriado. Não crie registros reais neste
repositório público. Nunca inclua segredo, token, senha, dado pessoal, URL privada,
payload, conteúdo de cliente ou log bruto.

```yaml
incidente_id: INC-AAAA-NNN
estado: aberto # aberto | contido | em_recuperacao | encerrado
detectado_em: "AAAA-MM-DDThh:mm:ss-03:00"
atualizado_em: "AAAA-MM-DDThh:mm:ss-03:00"
ativo: "nucleo | painel | ci | identidade | outro"
referencia_sanitizada: "identificador técnico público ou hash não sensível"
severidade: "SEV-1 | SEV-2 | SEV-3 | SEV-4"
resumo: "descrição objetiva sem dado pessoal ou segredo"
impacto_confirmado: "disponibilidade | integridade | confidencialidade | nenhum confirmado"
hipoteses: ["hipótese não confirmada"]
responsavel_incidente: "papel ou identificador interno não sensível"
responsavel_tecnico: "papel ou identificador interno não sensível"
linha_do_tempo:
  - em: "AAAA-MM-DDThh:mm:ss-03:00"
    acao: "ação executada"
    por: "papel"
    resultado: "resultado observável"
escalacao:
  samuel: "nao_necessaria | solicitada | respondida"
  motivo: "motivo sanitizado ou não aplicável"
  decisao_a2_id: null
tempos_observados:
  triagem_segundos: null
  contencao_segundos: null
  recuperacao_segundos: null
  total_segundos: null
recuperacao:
  criterio: "critério verificável específico do cenário"
  validado_em: null
  evidencia_sanitizada: "link/ID público ou referência privada fora deste repositório"
encerramento:
  causa: "confirmada | hipotese | desconhecida"
  descricao: "resumo sanitizado"
  encerrado_em: null
  pendencias:
    - tarefa: "VTX-NNN ou não aplicável"
      responsavel: "papel"
      prazo_proposto: "AAAA-MM-DD ou não definido"
```

Campos sem evidência permanecem nulos ou explicitamente desconhecidos. O modelo é
ilustrativo; não representa incidente real nem aprovação A2.

## 9. Checklist de encerramento

- [ ] Severidade e impacto final registrados; hipóteses separadas de fatos.
- [ ] RI e responsável técnico identificados.
- [ ] Contenção concluída e evidência mínima preservada sem segredo/dado pessoal.
- [ ] Escalação A2 realizada quando aplicável; nenhuma autorização presumida.
- [ ] Critério de recuperação verificado e timestamp registrado.
- [ ] Comunicação externa tratada por autoridade autorizada.
- [ ] Tempos calculados somente a partir de timestamps reais.
- [ ] Causa/limitações, prevenção, tarefas e responsáveis registrados.
- [ ] Nenhum risco ativo, validação pendente ou pendência sem responsável.

## 10. Referências

- [Observabilidade](observabilidade.md) — sinais, logs, métricas e traces.
- [Backup e restauração](backup-e-restauracao.md) — escopo, ensaios e limites de RPO/RTO.
- [Rotação e revogação de segredos](../seguranca/rotacao-de-segredos.md).
- [Contas e acessos](contas-e-acessos.md) — identidade e menor privilégio.
- [Governança e aprovações](../processos/governanca-e-aprovacoes.md) — A2/A3.
- [Pontos de aprovação](../processos/pontos-de-aprovacao.md) — gates de integração e produção.
