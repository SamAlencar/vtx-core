# Privacidade em IA: retenção zero, não treino e LGPD nos prompts

VTX-150. Fecha o item que a [LGPD e compliance técnico](../seguranca/lgpd-compliance.md) §2.7 deixou para esta tarefa: o checklist por provedor, a regra de minimização e a retenção zero. Vale para qualquer chamada a modelo de linguagem feita por produto da VTX (piloto interno med-hub incluído) e combina com a [orquestração de LLM](../engenharia/ia/orquestracao-llm.md) (VTX-148): o roteamento escolhe o modelo, esta política decide se o dado pode sair. Política executável pura em `core/privacidade_ia.py`, testes sintéticos em `tests/test_privacidade_ia.py`.

## 1. Conceitos

- **Provedor é operador** (LGPD art. 5º, VII) e, em geral, **transferência internacional** (art. 33): precisa de base legal e de mecanismo — adequação reconhecida pela ANPD ou cláusulas-padrão contratuais adotadas integralmente (Res. CD/ANPD nº 19/2024), como já registrado no guia de LGPD §2.6.
- **Não treino**: o contrato/fonte do provedor garante que prompts e saídas não treinam modelos. Sem essa garantia escrita, o provedor não recebe dado pessoal — promessa de marketing não conta.
- **Retenção zero (ZDR)**: o provedor não guarda prompt/saída além do processamento. ZDR depende de aprovação do provedor (muitas vezes por conta/endpoint e com exceções, ex.: monitoramento de abuso); só vale o que estiver aprovado e registrado, nunca o padrão presumido.
- **Minimização**: o prompt carrega o mínimo necessário à finalidade (art. 6º, III). Identificador que o modelo não precisa ler não sai: troca-se por placeholder e reidentifica-se só no servidor.
- **BYOK** (chave do próprio projetista/cliente): vale o contrato da conta de quem paga. A VTX não herda nem empresta garantia: o checklist registra o titular da conta e a política continua valendo para o que a VTX monta no prompt.
- **Classes de dado** para a decisão de envio: `sintetico` (fictício, sem titular), `pessoal` (identifica ou pode identificar pessoa) e `sensivel` (art. 11: saúde, biometria etc.). Sensível não vai ao prompt.

## 2. Metodologia

### 2.1 Checklist por provedor (antes do primeiro envio com dado pessoal)

Um registro por provedor × modelo × endpoint, conferido na fonte oficial (contrato/DPA/página de privacidade datada) e revisado a cada 180 dias ou a cada mudança de termos. Campo ausente, garantia não confirmada ou revisão vencida = provedor não aprovado para dado pessoal (fail-closed em `pendencias_provedor`).

| Campo | O que conferir | Evidência |
|---|---|---|
| `provedor`, `modelo`, `endpoint` | Quem processa, qual modelo e qual rota (a garantia pode variar por endpoint) | Contrato/página oficial |
| `nao_treina` | Não treino com prompts/saídas por contrato | Cláusula ou DPA |
| `retencao_zero_aprovada` | ZDR aprovado para esta conta/endpoint, com exceções nomeadas | Aprovação do provedor |
| `retencao_dias` | Dias de retenção declarados; para dado pessoal, zero | DPA/página de retenção |
| `dpa_assinado` | DPA/contrato de operador assinado | Documento assinado |
| `mecanismo_transferencia` | `adequacao-anpd`, `clausulas-padrao-anpd` ou `sem-transferencia` | Guia de LGPD §2.6 |
| `subprocessadores` | Lista vigente (vazia só se nenhum) | Página de subprocessadores |
| `regiao` | Região de processamento | Contrato/console |
| `exclusao_solicitavel` | Como pedir exclusão e em que prazo | DPA |
| `byok` / `titular_conta_byok` | Se a chave é do cliente, quem é o titular da conta | Registro do projeto |
| `fonte`, `revisado_em` | URL/documento conferido e data da conferência | Registro datado |

Nenhum provedor é pré-aprovado por este documento: contratar, assinar DPA, pedir ZDR ou aceitar termos é decisão do Samuel (A2) com custo/conta próprios. Até lá, produto da VTX roda com dado sintético ou com provedor já aprovado e registrado no projeto.

### 2.2 Regra de minimização (todo prompt, qualquer provedor)

1. **Classificar** antes de montar: sintético, pessoal ou sensível. Sensível para aqui — não vai ao prompt nem redigido por padrão.
2. **Remover o que o modelo não precisa**: nome, CPF, RG, e-mail, telefone, endereço, dado de terceiro e anexo sem filtro ficam fora; entra ID interno ou placeholder (`[CPF]`, `[EMAIL]`), reidentificado só no servidor.
3. **Redigir por máquina** como segunda barreira: `minimizar_prompt` troca padrões de CPF (com ou sem pontuação), e-mail, telefone (inclusive celular sem máscara) e cartão por placeholder e devolve só tipo e contagem dos achados — o valor original não vai para log, trace nem eval.
4. **Contexto mínimo**: só o trecho necessário à tarefa; histórico de conversa e arquivo inteiro só com finalidade registrada no PRD.
5. **Logs, traces e evals sem conteúdo pessoal**: registrar classe do dado, provedor/modelo, versão do prompt e contagem de redações; eval só com sintético.
6. **Saída que decide sobre a pessoa**: guardar insumo minimizado e versão do modelo para revisão (art. 20), sem guardar o dado bruto que a minimização removeu.

### 2.3 Decisão de envio

`decidir_envio(classe, texto, registro, hoje)` resume a política: sensível bloqueado; sintético permitido já minimizado; pessoal só com checklist completo e vigente, e mesmo assim sai minimizado. Classe desconhecida bloqueia. A decisão nunca devolve o valor redigido.

## 3. Exemplo sintético

Registro fictício aprovado e prompt fictício com identificador montado em tempo de execução nos testes: a decisão permite o envio do texto já com `[CPF]`/`[EMAIL]` e achados `{cpf: 1, email: 1}`. O mesmo prompt com registro sem ZDR aprovado, com retenção de 30 dias, com revisão vencida ou com dado classificado como sensível é bloqueado com o motivo nomeado. Nenhum dado real, provedor real ou conta entra no exemplo.

## 4. Checklist

- [x] Checklist por provedor com campos, evidência e validade de revisão definidos (§2.1)
- [x] Regra de minimização com classes de dado e redação sem vazar valor (§2.2)
- [x] Política executável fail-closed com testes sintéticos (`core/privacidade_ia.py`)
- [ ] Provedor real aprovado e registrado no projeto que for usar dado pessoal (A2 do Samuel: conta, DPA, ZDR)
- [ ] Redator ligado no harness do projeto concreto, com log só de contagens

## 5. Fontes

- Brasil. Lei 13.709/2018 (LGPD), arts. 5º, 6º, 7º, 11, 20 e 33: https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm
- ANPD, Res. CD/ANPD nº 19/2024 (transferência internacional e cláusulas-padrão), conforme o guia de LGPD §2.6 e §5.
- [LGPD e compliance técnico](../seguranca/lgpd-compliance.md) (VTX-031) e [orquestração de LLM](../engenharia/ia/orquestracao-llm.md) (VTX-148), na base.
- Política de treino/retenção de provedor específico: conferir na fonte oficial do provedor no ato do registro (§2.1); nenhuma é afirmada aqui sem essa conferência.
