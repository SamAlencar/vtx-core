# VTX-255 — Alerta de cliente defasado na ressincronização

Data: 2026-12-15. Entregável: `scripts/sincronizar_regras.py`.

## O que faltava

A verificação em lote (`--verificar-lote`) e os testes de cliente
atualizado/desatualizado, manifesto inválido/vazio e ausência de escrita já
estavam na `main`. A tarefa permanecia em andamento até validar o inventário
completo de repositórios-clientes gerados; nenhum inventário operacional
existia no `vtx-core` e os projetos-piloto estão fora do escopo.

## O que foi entregue

- Novo modo somente leitura `--verificar-inventario <inventario.json>` em
  `scripts/sincronizar_regras.py`, reutilizando o mesmo núcleo de verificação
  do `--verificar-lote` (mesma lista `GERIDOS`, mesma validação de destino,
  nenhuma escrita nos repositórios listados).
- Esquema estrito do inventário operacional:
  `{"clientes": [{"nome": "...", "caminho": "..."}]}`. Nome e caminho são
  obrigatórios, não vazios e únicos; campos extras são rejeitados para o
  inventário não virar depósito de dado de cliente.
- Alerta por cliente defasado: cada arquivo gerido divergente ou ausente é
  listado como `desatualizado: <nome>: <arquivo>`, com resumo
  `verificados/desatualizados/inválidos` e a versão esperada dos templates.
  Códigos de saída: 0 = todos atualizados (ou inventário vazio),
  1 = há cliente defasado, 2 = inventário ou destino inválido.
- Inventário vazio é válido e significa nenhum cliente gerado registrado,
  que é o estado atual fora dos projetos-piloto: a fase de primeiros
  clientes ainda não gerou repositório de cliente, e nenhum inventário
  operacional foi localizado no `vtx-core`.

## Onde o inventário real deve ficar

Fora deste repositório, em local privado: o inventário nomeia repositórios
de clientes e o `vtx-core` está público temporariamente para o CI rodar.
Ao gerar o primeiro cliente pelo bootstrap, registrar nome e caminho nesse
arquivo privado e rodar, a cada ressincronização de regras:

```text
python scripts/sincronizar_regras.py --verificar-inventario <inventario-privado.json>
```

Cliente defasado aparece no alerta antes de qualquer escrita; aplicar a
ressincronização continua sendo o modo sem `--verificar`, cliente a cliente,
com backup das divergências.

## Evidência

Testes novos em `tests/test_sincronizar_regras.py`:

- inventário vazio válido, sem escrever em lugar nenhum;
- alerta nomeia só o cliente defasado, preserva a alteração local e não
  cria arquivo ausente (ausência de escrita);
- rejeição de JSON inválido, esquema errado, campo extra, nome/caminho
  vazios, nome duplicado, caminho duplicado e destino inexistente.

Os testes existentes de `--verificar-lote` seguem cobrindo manifesto
atualizado/desatualizado/inválido sobre o mesmo núcleo refatorado.
Nenhum dado de cliente, segredo ou caminho real foi incluído.
