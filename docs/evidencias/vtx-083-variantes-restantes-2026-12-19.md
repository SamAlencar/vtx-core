# Evidência VTX-083 — variantes restantes do portão de preparação (2026-12-19)

VTX-083 segue **aguardando (parcial nomeada)**, sem conclusão: o pacote
de preparação continua sem ativar papel nenhum e o restante final segue
sendo gatilho comercial, validação por advogado/contador, condições
comerciais aprovadas e designação formal de encarregado, todos com o
Samuel. Base conferida pela API: `main` em `74285bf0` (merge do PR
nº 814, VTX-282 parcial nomeada); PRs abertos ao produzir: nº 817
VTX-158, nº 816 VTX-203 e nº 812 VTX-285, áreas disjuntas, não
tocados. Nenhuma das
38 pendentes do ROADMAP fecha integral agora sem decisão/evidência de
Samuel, coleta VTX-076, validação comercial ou concepção aprovada.

## Restante executável encontrado (sondagem só com sintético)

48 declarações sintéticas do mesmo mecanismo do portão mesclado em
2026-12-17 ainda passavam verdes no contrato: ativação por estado
(papéis em operação, função em exercício, já atendendo clientes,
atendimento iniciado, comercial operante), em inglês e em grafia leet,
letra espaçada, hífen entre palavras, hífen suave ou homóglifo
cirílico; execução já feita (fechamos o contrato, cobrança enviada,
pagamento efetuado, assina pelo Samuel, à revelia do Samuel);
conformidade por sinônimo (aderente à LGPD, em dia com a LGPD,
privacidade garantida, DPO atribuído); contato por CEP, RG, handle de
mensageria e telefone com ponto ou dígitos espaçados; preço por mês,
honorários, parcela, moeda europeia e valor por extenso; credencial
como login atribuído, chave de acesso ou senha do sistema sem o
separador clássico.

## Correção fail-closed

- `tests/test_vtx083_papeis_administrativos.py`: normalização também
  remove hífen suave e marcas invisíveis restantes e traduz homóglifos
  cirílicos/gregos comuns, só para detectar e sem ecoar valor; a
  varredura roda também sobre grafias equivalentes (hífen/sublinhado
  como espaço, dígito como letra só quando colado em letra — número
  puro de preço/telefone não muda — e letra espaçada colapsada).
  Padrões novos nas seis classes existentes, sem código novo.
- Regressão nova no mesmo teste com as variantes por classe, grafia
  espaçada e homóglifo, e controles legítimos adicionais (checklist de
  ativação, versão, encarregado formal como ato do Samuel, minuta
  enviada por referência, documento assinado fora do repositório).
- `knowledge/papeis/administrativos/README.md`: seção do portão de
  preparação espelhada. Ativação legítima continua mudando status,
  mestre, diário e contrato no mesmo pacote, com evidência do gatilho.
- Reconciliação: mestre só a nota da VTX-083, diário de 2026-12-19 com
  uma entrada `aguardando`, INDEX com esta evidência e registro de
  frequência do produtor com id único; status, título e entregável
  inalterados e ROADMAP só pelo gerador, nunca edição manual.

## Declaração de reuso

Reaproveitados, sem duplicar: o pacote e o contrato da VTX-083 já
mesclados (conjunto exato, agentes, roteamento e as seis classes de
violação), a governança A0–A3 citada nos documentos e o padrão de
normalização só para detectar dos endurecimentos recentes do
repositório. Nenhum validador genérico foi duplicado: catálogo, links
e backlog seguem com os validadores próprios. Lacuna procurada e não
encontrada: inventário versionado de grafias equivalentes fora deste
contrato; as equivalências ficaram locais ao teste, sem criar módulo
novo. Nenhuma minuta da VTX-160 foi tocada.

## Verificação do produtor

- Sondagem sintética: 48/48 declarações recusadas depois da correção
  (0 antes) e 10/10 controles legítimos aceitos.
- `tests/test_vtx083_papeis_administrativos.py`: 9/9 locais sobre os
  arquivos finais preparados, incluindo os cinco documentos sem
  violação.
- Ruff indisponível local nesta sessão (declarado); suíte completa e
  gerador do ROADMAP são o CI integral na HEAD exata, com revisão
  independente. Produtor não mescla nem revisa o próprio PR.

## Revisão corretora (watchdog 01:05, PR nº 818)

CI da HEAD despachada veio vermelho em dois gates, diagnosticados
pelo log: `lint-markdown` (linhas desta evidência começando com
número de PR eram lidas como título sem espaço, MD018) e `qualidade`
(ROADMAP com previsão de base 18/12; o gerador já produzia a base
19/12). Correções no mesmo PR: quebra de linha refeita sem perder
nenhum número, ROADMAP regenerado por `scripts/gerar_roadmap.py`
(status inalterado, só a data-base da previsão) e sondagem limitada
de variantes do mesmo mecanismo, só com sintético, que reproduziu
escapes da HEAD despachada e fechou no mesmo contrato fail-closed:
atendimento já feito e papéis habilitados, em vigor, roles enabled,
funções em funcionamento e grafia com separador interno entre letras;
execução por terceiro (assinou, cobrança emitida, proposta
encaminhada, pagamento feito, contrato firmado) e sem anuência ou
independentemente de Samuel; conformidade no plural, LGPD cumprida,
DPO/encarregado atribuído, responsável pela privacidade nomeado e
privacidade assegurada; CEP e RG sem rótulo e handle com dois-pontos
ou antes da plataforma; preço por mês, honorários/parcela/
investimento com dois-pontos, taxa mensal e extenso composto; login
e usuário atribuídos, senha do sistema nomeada e token de acesso.
Regressão nova da revisão no mesmo teste, sem sobrebloquear checklist
de ativação, preço a confirmar, encarregado formal como ato do
Samuel, minuta enviada por referência, documento assinado fora do
repositório, versão nem prosa de preparação; registro de frequência
do revisor com id único. Ruff indisponível local nesta sessão
(declarado); lint e suíte completa são o CI integral na HEAD final
exata, com veredito do revisor nessa HEAD.

## Restante nomeado (não concluído)

1. **Gatilho comercial (Samuel):** VTX próxima do primeiro cliente.
2. **Validação profissional (Samuel com advogado/contador):** minutas,
   regime/obrigação fiscal e designação formal de encarregado.
3. **Condições comerciais (Samuel):** preços e condições aprovados
   antes de qualquer proposta real.

Sem A2 executado, custo, publicação, assinatura, cobrança, segredo ou
dado real/pessoal; só sintético. Produtor não mescla nem revisa o
próprio PR.
