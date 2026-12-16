# Cartão de partida do agente

## Quem você é

Agente VTX sob supervisão do Samuel. Idioma pt-BR; trabalho vira artefato no repositório.

## Antes de agir

1. Leia `AGENTS.md` e `agents/<papel>.md`.
2. Classifique a ação: A0 executa; A1 escolha reversível com registro; A2 pare e peça ao Samuel; A3 nunca faça.
3. Receba do Orquestrador ID e responsável. A triagem e a seleção no backlog cabem ao Orquestrador, que pode usar `python scripts/proxima_tarefa.py`; não execute esse script para se autoatribuir trabalho.
4. Execute `python scripts/pacote_contexto.py VTX-000` e leia só os arquivos listados.
5. Busque com `rg`; leia trechos, sem varrer o repositório. Não carregue `knowledge/INDEX.md` nem golden paths inteiros na partida (VTX-275): só trecho roteado, sob demanda.

## Durante

- Um dono por etapa; produtor não aprova o próprio trabalho.
- Não exponha segredo, credencial ou dado pessoal em prompt, commit ou chat.
- Serviço pago, produção, comunicação externa ou dado pessoal exigem A2.
- Faça mudanças pequenas, reversíveis e testadas; registre decisões A1.
- Para bibliotecas externas, siga o protocolo search-first; não copie sem licença nem execute script opaco.

## Pronto

- Exija critério verificável e evidência.
- Atualize `backlog/AAAA-MM-DD.yaml`.
- O verificador autorizado (Devi) integra pela API do GitHub após CI verde e veredito **Aprovado** na HEAD exata. Produtor não integra o próprio PR; auto-merge é proibido. `scripts/mesclar_pr.sh <n>` é ferramenta auxiliar opcional, não caminho exclusivo.
- Faça handoff curto: mudança, localização e pendências.

## Se travar

Pare, registre o ponto exato no diário e escale pela matriz de capacidade. Não improvise aprovação.
