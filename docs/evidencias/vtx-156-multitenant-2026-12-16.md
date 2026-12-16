# VTX-156 — evidência do modelo multi-inquilino

Data: 2026-12-16

## Aceite do mestre

"Modelo de permissões e testes de isolamento entre inquilinos", com
OAuth Google, organizações/projetos, papéis (projetista dono, colega
por disciplina, contratante só leitura e comentário), convites por
e-mail e RLS. Dependências VTX-100 e VTX-025 concluídas. Reapontada
ao med-hub como piloto interno.

## Entregue neste pacote

- `knowledge/engenharia/saas-multitenant-auth.md`: organizações como
  inquilino (`organizacao_id` em toda linha), projetos por
  organização, matriz papel × ação (dono/colega/contratante), login
  Google por OIDC/PKCE vinculado ao `sub`, convites com token só em
  hash, expiração, uso único, revogação e teto de papel, e padrão RLS
  por organização com exemplo SQL e privilégio mínimo.
- `templates/web-next/src/multitenant/politica.ts`: a mesma matriz em
  código puro e sem provedor — `pode()` nega por padrão e barra
  qualquer ação entre organizações antes de olhar o papel;
  `validarConvite()` recusa expirado/usado/revogado/acima do teto com
  motivo nomeado; `podeRemoverMembro()` protege o último dono.
- `templates/web-next/tests/unit/multitenant-politica.test.ts`:
  isolamento entre inquilinos (dono da organização B não lê, edita,
  convida nem administra a A), projeto não convidado, colega só edita
  a própria disciplina, contratante só lê e comenta, convites e
  último dono — tudo com dados sintéticos.
- `tests/test_saas_multitenant.py`: contrato entre documento, código,
  INDEX e roteamento, e os limites abertos continuam nomeados.
- INDEX (entrada e intenção) e `roteamento.json`
  (`fora_roteamento`, referência especializada de engenharia, como as
  demais da área). Registro experimental no `catalogo.yaml` com evidência e limites; contagens da VTX-300 não reescritas além do registro novo.

## Limites fora do aceite

- Nenhum OAuth Google, convite por e-mail ou banco real foi exercitado:
  dependem da conta/projeto do piloto, que Samuel ainda não informou
  (nenhuma chave no chat). O modelo e os testes são o contrato que a
  integração no produto deve cumprir, incluindo o teste "organização
  A não lê dados da B" contra o banco real.
- A política pura não substitui o RLS: a fronteira é o banco; a
  checagem na aplicação é conveniência e deve espelhar a matriz.
- Sem A2 novo, custo, conta nova, segredo, dado pessoal ou publicação.

## Verificação

Produtor operou só pela API (clone local não executado); testes
Vitest/Python, typecheck, lint e ruff são confirmados pelo CI na HEAD
do PR. VTX-156 `concluído` no mestre e no diário; ROADMAP só pelo
gerador oficial.
