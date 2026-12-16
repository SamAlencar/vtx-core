# Golden path 4 — Migração e rollback

> VTX-268 · Padrão 4 de 5 · Autocontido: leia só este arquivo para adaptar.

## Entrada

Pedido típico: "renomear/dividir coluna sem parar o sistema".
Pré-condições: código antigo e novo convivem durante a transição e
há backup/restauração testados antes de qualquer passo destrutivo.
Saída esperada: mudança em etapas reversíveis (expandir → migrar →
contrair), cada uma com rollback ensaiado, não só escrito.

## Arquivos

- `db/migrations/NNNN_expandir.sql` — adiciona o novo, sem remover.
- `db/migrations/NNNN_contrair.sql` — remove o antigo, etapa final.
- `db/migrations/NNNN_rollback.sql` — desfaz a etapa correspondente.
- `tests/test_migracao.py` — sobe, desce e confere os dados.

## Código mínimo

Exemplo: dividir `nome` em `nome` + `sobrenome`. Expandir primeiro,
com coluna nova anulável e escrita dupla no código; só contrair
depois que nenhum código lê o formato antigo.

```sql
-- expandir: coluna nova anulável; o nome antigo continua legível.
alter table pessoas add column sobrenome text;
-- backfill em lote retomável (repita até afetar 0 linhas): o
-- sobrenome é tudo após o primeiro espaço e `nome` vira só o
-- primeiro nome, na mesma atualização — sem isso a leitura
-- tolerante duplicaria o sobrenome.
update pessoas
   set sobrenome = substring(nome from position(' ' in nome) + 1),
       nome = split_part(nome, ' ', 1)
 where id in (select id from pessoas
               where sobrenome is null and position(' ' in nome) > 0
               limit 1000);
-- rollback do expandir: recombine antes de dropar a coluna.
-- update pessoas set nome = trim(nome || ' ' || coalesce(sobrenome, ''));
-- alter table pessoas drop column sobrenome;
```

```python
def nome_completo(pessoa):
    """Leitura tolerante durante a transição: novo ou antigo."""
    if not isinstance(pessoa, dict):
        raise ValueError("pessoa inválida")
    nome = pessoa.get("nome")
    if not isinstance(nome, str) or not nome.strip():
        raise ValueError("nome ausente")
    sobrenome = pessoa.get("sobrenome")
    if isinstance(sobrenome, str) and sobrenome.strip():
        return f"{nome.strip()} {sobrenome.strip()}"
    return nome.strip()
```

Regras do padrão: migração pequena e nomeada por etapa; nada de
`drop`/`rename` na mesma entrega que introduz o substituto; índice
grande com criação concorrente quando o banco suporta; backfill em
lotes com retomada, nunca um `update` gigante sem limite; rollback
de cada etapa executado em teste com dado sintético antes do merge.

## Testes

- Subir a migração em banco de teste com dados representativos
  (inclui nulo, vazio e valor no limite) e conferir o resultado.
- Descer (rollback) e conferir que o esquema e os dados voltam.
- Código antigo e novo leem/escrevem durante a janela de transição.
- Backfill interrompido no meio retoma sem duplicar nem pular linha.

## Comandos

```bash
python -m pytest tests/test_migracao.py -q
psql "$DATABASE_URL_TESTE" -f db/migrations/NNNN_expandir.sql
psql "$DATABASE_URL_TESTE" -f db/migrations/NNNN_rollback.sql
```

## Erros comuns

- Renomear coluna e trocar o código no mesmo deploy: qualquer
  instância antiga quebra e o rollback vira restauração de backup.
- Rollback que nunca rodou: descobre-se no incidente que ele falha.
- Backfill sem lote travando a tabela em horário de uso.
- Contrair (remover o antigo) antes de confirmar que nada mais lê.

## Anti-padrões

- Editar migração já aplicada em vez de criar a próxima.
- Migração destrutiva sem backup restaurado em ensaio.
- "Rollback" que apaga dado criado depois da migração sem avisar.

## Adaptação

Troque tabela/colunas mantendo expandir → migrar → contrair, leitura
tolerante na transição e rollback ensaiado por etapa. Se a mudança
for só aditiva (coluna/tabela nova), uma etapa basta — mas o rollback
continua ensaiado. Referência quando precisar aprofundar: modelagem
de dados e backup/restauração na base; este exemplo basta para
começar.
