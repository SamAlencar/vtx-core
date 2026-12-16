# SaaS multi-inquilino: login Google, papéis por disciplina e convites

> Engenharia · VTX-156 · Revisado em 2026-12-16
> Política executável: `templates/web-next/src/multitenant/politica.ts`
> (testes: `templates/web-next/tests/unit/multitenant-politica.test.ts`).
> Reapontada ao med-hub como piloto interno: os papéis abaixo são os de
> parceiro do piloto, sem conta, provedor ou dado pessoal real.

## 1. Conceitos

- **Organização** é o inquilino: toda linha de dado de cliente carrega
  `organizacao_id` e nenhuma consulta atravessa essa fronteira.
- **Projeto** pertence a exatamente uma organização. Membro que não é
  dono só acessa os projetos para os quais foi convidado.
- **Papéis**: `dono` (projetista responsável pela organização),
  `colega` (projetista de uma ou mais disciplinas) e `contratante`
  (só leitura e comentário). Não existe papel implícito: sem linha de
  membro, sem acesso — negar por padrão.
- **Login Google** (OAuth/OIDC) identifica a pessoa; autorização é
  sempre a linha de membro. Conta Google sem convite aceito não entra
  em organização nenhuma.

## 2. Metodologia

### 2.1 Matriz papel × ação

| Ação | dono | colega | contratante |
|---|---|---|---|
| `projeto.ler` | sim | sim (projetos convidados) | sim (projetos convidados) |
| `projeto.editar` | sim | só na própria disciplina | não |
| `projeto.comentar` | sim | sim | sim |
| `membro.convidar` | sim | não | não |
| `membro.remover` | sim | não | não |
| `organizacao.administrar` | sim | não | não |

A mesma matriz vive em código puro (`pode()` em `politica.ts`) e deve
ser imposta de novo no banco por RLS: a checagem na aplicação é
conveniência, a do banco é a fronteira. Colega lê e comenta o projeto
inteiro ao qual foi convidado, mas só edita recursos da própria
disciplina (ex.: modelo estrutural × elétrico).

### 2.2 Login Google

- Fluxo OAuth 2.0/OIDC com PKCE pelo provedor de auth do projeto
  (Supabase Auth no template); sem senha própria guardada.
- Vincular a conta pelo identificador estável do provedor
  (`sub`), nunca só pelo e-mail, que pode mudar ou ser reutilizado.
- Primeiro acesso sem convite: criar organização própria (vira dono)
  ou aguardar convite; nunca entrar em organização alheia por domínio
  de e-mail sem decisão explícita do dono.
- Sessão curta com refresh rotativo; revogar membro encerra o acesso
  dele na hora, mesmo com sessão viva (a linha de membro some e o RLS
  passa a negar).

### 2.3 Convites por e-mail

- Token aleatório de uso único, guardado só como hash
  (`tokenHash`); o token puro vai no link e nunca é persistido.
- Expiração curta (7 dias no modelo), revogação pelo dono a qualquer
  momento e aceite vinculado ao e-mail convidado.
- Teto de papel: ninguém concede papel acima do próprio e só o dono
  concede `dono` (`validarConvite()` recusa com motivo nomeado:
  `expirado`, `usado`, `revogado`, `papel_excede_convidante`).
- O último dono não pode ser removido nem rebaixado
  (`podeRemoverMembro()`); transferência de propriedade é ato do dono
  atual, registrado.

### 2.4 RLS (a fronteira no banco)

Toda tabela de cliente tem `organizacao_id` e RLS ligado, com
políticas por papel a partir da tabela de membros — nunca confiar em
filtro montado pelo cliente:

```sql
alter table public.projetos enable row level security;

create policy projetos_leitura on public.projetos
  for select to authenticated
  using (exists (
    select 1 from public.membros m
    where m.organizacao_id = projetos.organizacao_id
      and m.usuario_id = (select auth.uid())
  ));

create policy projetos_escrita on public.projetos
  for update to authenticated
  using (exists (
    select 1 from public.membros m
    where m.organizacao_id = projetos.organizacao_id
      and m.usuario_id = (select auth.uid())
      and m.papel in ('dono', 'colega')
  ))
  with check (exists (
    select 1 from public.membros m
    where m.organizacao_id = projetos.organizacao_id
      and m.usuario_id = (select auth.uid())
      and m.papel in ('dono', 'colega')
  ));
```

Regras que acompanham: revogar privilégios amplos e conceder só as
operações explícitas ao papel `authenticated` (padrão do módulo
`dados-com-rls` do template); chave de serviço nunca vai ao cliente;
função `security definer` só com `search_path` fixo e justificativa;
toda tabela nova nasce com `organizacao_id`, RLS e teste de
isolamento, ou não entra.

## 3. Exemplos

Exercício sintético completo nos testes Vitest do template
(`multitenant-politica.test.ts`), só com dados fictícios:

- dono da organização B não lê, edita, convida nem administra nada da
  organização A — isolamento entre inquilinos antes de qualquer papel;
- colega estrutural edita o modelo estrutural, não edita o elétrico,
  mas lê e comenta o projeto inteiro;
- contratante lê e comenta, nunca edita;
- convite expirado, já usado ou revogado é recusado com motivo;
  colega não convida dono; dono de outra organização não convida;
- último dono não é removível.

## 4. Checklist

- [x] Modelo de permissões: organizações, projetos, papéis por
  disciplina e matriz papel × ação em documento e código puro.
- [x] Testes de isolamento entre inquilinos (organização, projeto e
  disciplina) e de convites (expiração, uso único, revogação, teto).
- [x] Padrão RLS por organização com exemplo SQL e regras de
  privilégio mínimo.
- [ ] OAuth Google e convite por e-mail reais contra provedor: fora
  deste aceite, dependem da conta/projeto do piloto (sem chave no
  chat); o modelo acima é o contrato que a integração deve cumprir.
- [ ] Migração RLS aplicada em banco real do piloto com o teste
  "organização A não lê dados da B" contra o banco: idem, é a
  integração no produto, não o modelo.

## 5. Fontes

- Briefing de plataforma-projetos e lacunas F13:
  `projects/plataforma-projetos/docs/lacunas-vtx.md`.
- Módulos do template: `templates/web-next/modulos/auth-supabase/` e
  `templates/web-next/modulos/dados-com-rls/` (VTX-200).
- Dependências concluídas: VTX-100 (Supabase) e VTX-025 (modelagem de
  dados e bancos).
- Evidência: `docs/evidencias/vtx-156-multitenant-2026-12-16.md`.
