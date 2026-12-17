---
name: partida-e-contexto
description: Use ao abrir uma sessão no vtx-core, diagnosticar o ambiente, escolher a próxima tarefa do backlog e montar o pacote de contexto mínimo antes de executar.
---

# Partida e contexto

## Quando usar

Início de sessão, troca de ambiente ou antes de assumir uma tarefa.
Objetivo: ambiente conferido, tarefa escolhida pelo backlog e
contexto mínimo carregado, sem varrer o repositório.

## Comandos (na raiz do repositório)

```bash
python scripts/doctor.py
python scripts/partida.py --check-only
python scripts/proxima_tarefa.py
python scripts/pacote_contexto.py VTX-081
```

Troque `VTX-081` pelo id da tarefa assumida.

## Como ler a saída

- `doctor.py` é somente leitura e não imprime valores de variáveis
  de ambiente: ferramenta ausente aparece como achado, não como
  sucesso. Corrija o ambiente ou declare o limite; não instale nada
  por conta própria.
- `partida.py --check-only` valida sem alterar arquivos locais. O
  modo padrão prepara o clone e instala o hook local: use só quando
  essa escrita local for a intenção declarada.
- `proxima_tarefa.py` mostra a tarefa em andamento ou a próxima
  `a fazer` de menor prioridade; tarefa `aguardando` não entra na
  fila. Não escolha tarefa fora dessa ordem sem despacho explícito.
- `pacote_contexto.py <id>` monta o contexto da tarefa; leia o
  pacote e o cartão de partida antes de abrir outros arquivos.

## Limites

- Nenhum comando aqui aprova escopo, custo ou produção: A2 continua
  com Samuel.
- Se o pacote apontar arquivo inexistente, registre a lacuna no
  registro de frequência em vez de improvisar o conteúdo.
