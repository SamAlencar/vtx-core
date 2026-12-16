# Golden path 1 — Endpoint autorizado e RLS

> VTX-268 · Padrão 1 de 5 · Autocontido: leia só este arquivo para adaptar.

## Entrada

Pedido típico: "criar endpoint que lista os recursos do usuário
logado". Pré-condições: autenticação já emite um identificador de dono
confiável (nunca vindo do corpo da requisição) e o banco suporta
Row Level Security (RLS) ou equivalente. Saída esperada: rota que só
enxerga linhas do próprio dono, mesmo se o cliente pedir outro id.

## Arquivos

- `db/migrations/NNNN_recursos_rls.sql` — tabela, RLS e políticas.
- `app/recursos.py` — handler fino: autentica, valida, consulta.
- `tests/test_recursos.py` — dono A não lê nem escreve dado do dono B.

## Código mínimo

A defesa é em duas camadas independentes: política no banco
(fail-closed) e filtro explícito na consulta. Se uma falhar, a outra
segura; nenhuma das duas confia em id enviado pelo cliente.

```sql
create table recursos (
  id uuid primary key,
  dono_id uuid not null,
  titulo text not null check (char_length(titulo) between 1 and 200)
);
alter table recursos enable row level security;
alter table recursos force row level security;
create policy recursos_do_dono on recursos
  using (dono_id = auth.uid())
  with check (dono_id = auth.uid());
```

```python
def listar_recursos(sessao, banco):
    """Lista só os recursos do dono autenticado; sem sessão, recusa."""
    dono_id = getattr(sessao, "dono_id", None)
    if isinstance(dono_id, str):
        dono_id = dono_id.strip()
    if not dono_id:
        return 401, {"erro": "não autenticado"}
    linhas = banco.consultar(
        "select id, titulo from recursos where dono_id = %s order by titulo",
        (dono_id,),
    )
    return 200, {"recursos": linhas}
```

Note: `force row level security` faz a política valer também para o
dono da tabela; sem isso, uma conexão privilegiada ignora a política
em silêncio. Papel de serviço (service role) só em job interno
nomeado, nunca no caminho da requisição do usuário.

## Testes

- Sem sessão: `401` e nenhuma consulta executada.
- Dono A lista: só linhas de A, mesmo com `?dono_id=B` na URL
  (parâmetro ignorado, não obedecido).
- Dono A tenta inserir linha com `dono_id=B`: o `with check` recusa.
- Consulta direta no banco como usuário A: linhas de B invisíveis
  (prova da RLS, não só do handler).

## Comandos

```bash
python -m pytest tests/test_recursos.py -q
psql "$DATABASE_URL_TESTE" -f db/migrations/NNNN_recursos_rls.sql
```

## Erros comuns

- Filtrar só no handler e deixar a tabela sem RLS: qualquer outra
  rota ou relatório vaza o dado.
- Aceitar `dono_id` do corpo/query e "conferir depois": a conferência
  some no primeiro refactor.
- Política com `using (true)` "temporária" que vai para produção.
- Erro 404 vs 403 vazando existência: recurso de outro dono responde
  como inexistente para quem não é dono.

## Anti-padrões

- Desligar RLS para "fazer o teste passar".
- Usar chave de serviço no frontend ou no endpoint do usuário.
- Autorização só na interface (esconder botão não é controle).

## Adaptação

Troque `recursos`/`titulo` pelo recurso real, mantenha `dono_id`
derivado da sessão, as duas camadas e os quatro testes. Se o modelo
for multi-inquilino, `dono_id` vira `inquilino_id` e a política passa
a conferir associação do usuário ao inquilino — o resto não muda.
Referência quando precisar aprofundar: design de APIs e segurança na
base de conhecimento; este exemplo basta para começar.
