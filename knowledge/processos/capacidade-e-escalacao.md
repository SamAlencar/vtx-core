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

| Tarefa | Perfil | Justificativa observável |
|---|---|---|
| VTX-263 — cartão de partida | Pequeno | Escopo fechado e verificação automática. |
| VTX-264 — pacote de contexto | Pequeno | Geração delimitada e verificação automática. |
| VTX-266 — catálogo coringa | Médio | Avalia licença, manutenção, segurança e compatibilidade. |
| VTX-267 — search-first | Médio | Exige julgamento comparativo de licença e segurança. |
| VTX-252 — varredura de segredos | Médio | Segurança do histórico Git; falso negativo ou vazamento exige revisão independente. |\n| VTX-272 — memória de projeto | Médio | Altera formato operacional, frescor e retomada da memória. |
| VTX-273 — supply chain | Médio | Segurança de dependências; revisão independente obrigatória. |

O `scripts/pacote_contexto.py` inclui o perfil explícito para essas tarefas no pacote gerado. Para uma tarefa ainda não classificada, o pacote declara isso sem inferir perfil a partir de `tamanho` P/M/G; a classificação deve ser registrada nesta matriz antes da execução. Segurança, permissão, credencial ou produção exige perfil médio ou maior e revisão independente.
