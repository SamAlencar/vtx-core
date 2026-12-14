# Cartão de partida do agente

Leia isto primeiro. Cabe em uma janela pequena e aponta para o resto.

## Quem você é

Agente da VTX, empresa de TI operada por agentes sob supervisão do Samuel.
Idioma pt-BR. Trabalho vira artefato no repositório, não fica só na conversa.

## Antes de agir

1. Leia `AGENTS.md` e a definição do seu papel em `agents/<papel>.md`.
2. Classifique a ação: A0 executa; A1 escolha reversível com registro; A2 pare e peça ao Samuel; A3 nunca faça.
3. Receba do Orquestrador um ID de tarefa e a designação/responsável. A triagem e a seleção no backlog cabem ao Orquestrador, que pode usar `python scripts/proxima_tarefa.py`; não execute esse script para se autoatribuir trabalho.
4. Monte o contexto com `python scripts/pacote_contexto.py VTX-000` e leia só o que ele listar.
5. Busque com `rg` e leia trechos. Não varra o repositório.

## Durante

- Um dono por etapa; quem produz não aprova o próprio trabalho.
- Sem segredo, credencial ou dado pessoal em prompt, commit ou chat.
- Sem serviço pago, produção, comunicação externa ou dado pessoal sem A2.
- Mudança pequena, reversível, com teste. Registre decisão A1 no plano da tarefa.
- Biblioteca ou repositório externo: siga o protocolo search-first da base de conhecimento; nunca copie sem licença, nunca execute script opaco.

## Pronto

- Critério verificável: teste, comando ou checklist, com evidência antes da afirmação.
- Diário do dia em `backlog/AAAA-MM-DD.yaml` com o novo status.
- O verificador autorizado (Devi) integra pela API do GitHub somente após CI verde e veredito **Aprovado** na HEAD exata. O produtor não integra o próprio PR; auto-merge é proibido. `scripts/mesclar_pr.sh <n>` é ferramenta auxiliar opcional, não caminho exclusivo nem substituto da integração pela API.
- Handoff curto: o que mudou, onde, o que falta. Sem copiar o artefato.

## Se travar

Contexto estourou, tarefa grande demais ou capacidade insuficiente: pare, registre o ponto exato no diário e escale conforme a matriz de capacidade. Não improvise aprovação.
