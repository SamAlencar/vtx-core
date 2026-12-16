# VTX-200 — fechamento: módulos reutilizáveis integrados por segundo projeto

Data: 2026-12-16. Pacote do produtor sobre a main
`a18e87ad5969c4579becf144342bf20445f43926` (73 pendentes),
ressincronizado pelo revisor sobre a main
`b2c37ccc32cd49af365813b92363725ddd9430ff` (70 pendentes; ROADMAP pelo
gerador oficial com 69). Só pela API, sem executar clone local; suíte e
lint pelo CI do PR.

## Aceite e evidência

Aceite do mestre: módulos reutilizáveis extraídos do med-hub em
`templates/web-next/modulos/`, com integração por segundo projeto
(>=2 módulos em <=1 dia). Consentimento LGPD depende da HU-04 real
(VTX-246) e cobrança recorrente está fora do escopo — ambos preservados
como limites, não antecipados.

Já estava na main: `auth-supabase` (domínio de conta + adaptador Supabase
Auth) e `dados-com-rls` (migração de referência com RLS por dono), com
testes Vitest no CI do template.

Fechamento neste PR:

- Consumidor sintético segundo projeto em
  `templates/web-next/tests/unit/modulos-consumidor.test.ts`: copia
  `auth-supabase/src/` para `lib/auth-supabase/`, copia a migração de
  `dados-com-rls` renomeando a tabela (`registros_usuario` →
  `notas_usuario`, RLS e política por dono preservadas), compila o código
  do consumidor com o TypeScript do template e executa cadastro, login e
  recuperação com cliente falso e dados sintéticos. São três passos de
  cópia/renomeação — integração demonstrada em minutos de CI, muito abaixo
  do teto de 1 dia do aceite.
- Endurecimento fail-closed encontrado ao integrar: `entrar` recusava
  destino externo só por convenção do README (open redirect aberto no
  código); URLs de confirmação/recuperação aceitavam qualquer texto;
  senha só de espaços e sem teto (truncamento silencioso do bcrypt acima
  de 72 bytes); e-mail sem normalização; adaptador sem cliente lançava erro cru
  em vez de falhar fechado. Tudo recusado/normalizado antes da porta, com
  testes sintéticos no mesmo arquivo.
- `templates/web-next/modulos/README.md` reconciliado com a integração e
  os limites, sem apagar os limites existentes.

## Limites nomeados

- Consumidor sintético com cliente falso: não substitui ensaio com
  Supabase/Postgres reais, teste com dois usuários no banco do projeto
  consumidor nem configuração do painel (confirmação de e-mail, expiração
  de recuperação) — responsabilidade do projeto que adotar os módulos.
- Módulo de consentimento LGPD só após a HU-04 real e aprovada (VTX-246);
  cobrança recorrente fora do escopo, como no mestre.
- Bump do template em 1.6.0 (`VERSION`/`CHANGELOG`/
  `templates/INVENTARIO.json`, com `tests/unit/modulos-consumidor.test.ts`
  inventariado — a ausência dele era o CI `unittest` vermelho da HEAD do
  produtor); se a main avançar com outro bump antes do merge, a
  ressincronização renumera. Correções do revisor na ressincronização:
  destino com controle codificado (`%09`) e URL de retorno com espaço ou
  barra invertida recusados; código de erro desconhecido do provedor,
  inclusive herdado do protótipo (`toString`/`constructor`), falha
  fechado com `indisponivel`; README do `auth-supabase` reconciliado.
- Sem A2, custo, conta, segredo, dado pessoal ou publicação. Produtor não
  mescla o próprio PR; ROADMAP só pelo gerador oficial
  `scripts/gerar_roadmap.py`.
