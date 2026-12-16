# VTX-302 — secret scanning habilitado onde gratuito (2026-12-16)

Decisão A2-2026-006 de Samuel em 2026-12-16 15:10
America/Sao_Paulo: habilitar secret scanning onde for gratuito, sem
custo novo; onde exigir plano pago, não habilitar e nomear a
pendência. Execução pela API do GitHub (helper `custom.github-vtx`,
comandos `repo-security` e `enable-secret-scanning`, estendidos nesta
rodada com guarda de visibilidade e status esperado). Nenhum valor de
segredo foi lido, impresso ou registrado; só status de configuração.

## Escopo e estado anterior

O escopo é o inventário completo do owner da VTX-302: nove
repositórios, todos públicos. Repositório público tem secret scanning
gratuito; nenhum repositório privado entrou na rodada, nenhuma
visibilidade ou billing foi alterado.

| Repositório | Visibilidade | Secret scanning antes | Push protection antes |
|---|---|---|---|
| `SamAlencar/vtx-core` | público | desabilitado | desabilitada |
| `SamAlencar/painel-central` | público | habilitado | habilitada |
| `SamAlencar/vtx-acompanhamento` | público | desabilitado | desabilitada |
| `SamAlencar/plataforma-projetos` | público | desabilitado | desabilitada |
| `SamAlencar/4medco-med-hub` | público | desabilitado | desabilitada |
| `SamAlencar/acestep-runpod` | público | habilitado | habilitada |
| `SamAlencar/percept-drive` | público | desabilitado | desabilitada |
| `SamAlencar/pub-policy` | público | habilitado | habilitada |
| `SamAlencar/tek-token` | público | habilitado | habilitada |

## Execução e verificação

Habilitação um a um pela API, primeiro no `vtx-core` e, confirmado o
efeito, nos outros quatro desabilitados. Cada chamada conferiu
visibilidade pública e status desabilitado antes de escrever, alterou
somente `security_and_analysis.secret_scanning` e releu o repositório
depois. Resultado verificado nos nove:

| Repositório | Secret scanning depois | Push protection depois | Como |
|---|---|---|---|
| `SamAlencar/vtx-core` | habilitado | desabilitada | habilitado nesta rodada |
| `SamAlencar/painel-central` | habilitado | habilitada | já estava |
| `SamAlencar/vtx-acompanhamento` | habilitado | desabilitada | habilitado nesta rodada |
| `SamAlencar/plataforma-projetos` | habilitado | desabilitada | habilitado nesta rodada |
| `SamAlencar/4medco-med-hub` | habilitado | desabilitada | habilitado nesta rodada |
| `SamAlencar/acestep-runpod` | habilitado | habilitada | já estava |
| `SamAlencar/percept-drive` | habilitado | desabilitada | habilitado nesta rodada |
| `SamAlencar/pub-policy` | habilitado | habilitada | já estava |
| `SamAlencar/tek-token` | habilitado | habilitada | já estava |

Nove de nove com secret scanning habilitado, sem custo. Nenhum
repositório do escopo ficou bloqueado por plano pago ou permissão. O
achado B-07 fica resolvido quanto ao secret scanning.

## Limites nomeados

- Push protection não foi alterada nesta decisão: segue habilitada
  nos quatro anteriores e desabilitada nos cinco recém-habilitados.
  Habilitar é decisão A2 separada de Samuel.
- Proteção de branch (B-09), intenção dos repositórios não
  referenciados, token de leitura para cobertura plena pelo
  agendamento e primeiro run comprovado da cobertura contínua seguem
  pendentes.
- Repositórios privados fora do inventário público da VTX-302 não
  foram tocados; neles, secret scanning pode exigir plano pago e só
  entra com decisão e custo aprovados.
- Alertas que o secret scanning venha a abrir nos cinco
  recém-habilitados serão tratados pela cobertura contínua e pela
  rotina de segurança, sem reproduzir valores.

A VTX-302 permanece **parcial nomeada** pelos itens acima. Sem custo,
segredo, dado pessoal ou mudança de visibilidade nesta rodada;
ROADMAP inalterado (status efetivo segue pendente).
