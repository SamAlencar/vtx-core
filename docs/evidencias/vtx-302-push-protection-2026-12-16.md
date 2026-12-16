# VTX-302 — push protection habilitada onde gratuito (2026-12-16)

Decisão A2-2026-007 de Samuel em 2026-12-16 18:44
America/Sao_Paulo: habilitar push protection onde for gratuito, sem
custo novo. Execução pela API do GitHub (helper `custom.github-vtx`,
comandos `repo-security` e `enable-push-protection`, este estendido
nesta rodada com guarda de visibilidade pública esperada e status
atual esperado, recusando repositório privado onde a proteção pode
exigir plano pago). Nenhum valor de segredo foi lido, impresso ou
registrado; só status de configuração.

## Escopo e estado anterior

O escopo é o inventário completo do owner da VTX-302: nove
repositórios, todos públicos e todos com secret scanning habilitado
(decisão A2-2026-006). Repositório público tem push protection
gratuita; nenhum repositório privado entrou na rodada, nenhuma
visibilidade ou billing foi alterado.

| Repositório | Visibilidade | Secret scanning antes | Push protection antes |
|---|---|---|---|
| `SamAlencar/vtx-core` | público | habilitado | desabilitada |
| `SamAlencar/painel-central` | público | habilitado | habilitada |
| `SamAlencar/vtx-acompanhamento` | público | habilitado | desabilitada |
| `SamAlencar/plataforma-projetos` | público | habilitado | desabilitada |
| `SamAlencar/4medco-med-hub` | público | habilitado | desabilitada |
| `SamAlencar/acestep-runpod` | público | habilitado | habilitada |
| `SamAlencar/percept-drive` | público | habilitado | desabilitada |
| `SamAlencar/pub-policy` | público | habilitado | habilitada |
| `SamAlencar/tek-token` | público | habilitado | habilitada |

## Execução e verificação

Habilitação um a um pela API nos cinco desabilitados. Cada chamada
conferiu visibilidade pública e status desabilitado antes de
escrever, alterou somente
`security_and_analysis.secret_scanning_push_protection` e releu o
repositório depois. Conferência final `repo-security` nos nove:

| Repositório | Secret scanning depois | Push protection depois | Como |
|---|---|---|---|
| `SamAlencar/vtx-core` | habilitado | habilitada | habilitada nesta rodada |
| `SamAlencar/painel-central` | habilitado | habilitada | já estava |
| `SamAlencar/vtx-acompanhamento` | habilitado | habilitada | habilitada nesta rodada |
| `SamAlencar/plataforma-projetos` | habilitado | habilitada | habilitada nesta rodada |
| `SamAlencar/4medco-med-hub` | habilitado | habilitada | habilitada nesta rodada |
| `SamAlencar/acestep-runpod` | habilitado | habilitada | já estava |
| `SamAlencar/percept-drive` | habilitado | habilitada | habilitada nesta rodada |
| `SamAlencar/pub-policy` | habilitado | habilitada | já estava |
| `SamAlencar/tek-token` | habilitado | habilitada | já estava |

Nove de nove com secret scanning e push protection habilitados, sem
custo. Nenhum repositório do escopo ficou bloqueado por plano pago ou
permissão.

## Limites nomeados

A VTX-302 segue parcial nomeada. Pendências restantes exatas:

- proteção de branch (achado B-09): só o `vtx-core` tem branch padrão
  protegida; proteger as demais é decisão A2 de Samuel;
- intenção dos repositórios públicos não referenciados
  (`acestep-runpod`, `percept-drive`, `pub-policy`, `tek-token`) não
  registrada no `vtx-core`: confirmar é decisão de Samuel;
- token de leitura para cobertura plena dos outros repositórios pelo
  agendamento da cobertura contínua: decisão A2 de Samuel;
- primeiro run comprovado da cobertura contínua
  (`vtx-302-auditar-superficies.yml`) ainda pendente de evidência.

Sem custo, segredo, dado pessoal, publicação ou mudança de
visibilidade/billing nesta rodada. Produtor não mescla nem revisa o
próprio PR.
