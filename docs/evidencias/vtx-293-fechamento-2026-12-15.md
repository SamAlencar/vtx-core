# VTX-293 — reconciliação e fechamento documental

Data: 15/12/2026

## Base e resultado

- Base exata da branch: `3b42016298c19690797538382240d65e2136a4b4`.
- A `main` foi conferida nesse mesmo SHA antes da criação da branch.
- Esta entrega consolida o procedimento, os testes de aceite, a evidência e o status do backlog em um único pacote.
- VTX-293 permanece **em andamento/parcial**. A documentação e o contrato estão prontos; falta evidência operacional observada.

## Reconciliação dos incrementos já incorporados

A base já contém, sem necessidade de duplicação:

- `knowledge/seguranca/auditoria-de-acessos.schema.json`: JSON Schema Draft 2020-12 para eventos sanitizados.
- `scripts/validar_eventos_auditoria.py`: validador JSONL somente leitura, com limites de arquivo/linha, processamento incremental, diagnóstico sanitizado e falha fechada.
- `tests/test_validar_eventos_auditoria*.py`: cobertura acumulada do validador, incluindo UTF-8, JSON estrito, limites, falhas de I/O/schema e leitura sem escrita.
- `docs/evidencias/vtx-293-*.md`: evidências específicas dos incrementos anteriores, preservadas como histórico.

Este pacote não replica nem reabre esses incrementos. Ele completa a rastreabilidade do procedimento, amplia os testes do aceite documental e reconcilia o backlog.

## Aceite documental coberto

| Pergunta | Campo/controle | Evidência |
|---|---|---|
| Qual agente/papel? | `actor_role` e referência opaca `actor_ref` | Exemplo sintético e teste automatizado |
| Qual acesso? | Apelido não secreto `access_ref` | Exemplo sintético e teste automatizado |
| Quando? | `timestamp_utc`, UTC/RFC 3339, instante observado na origem | Exemplo sintético e teste automatizado |
| Para quê? | `purpose`, correlacionado a `task_ref` e execução | Exemplo sintético e teste automatizado |
| E se negado/falho? | `decision` e `result` aceitam estados negativos | Teste automatizado de acesso negado/falha |
| Como evitar exposição? | Identificadores opacos; proibição de credenciais, dados pessoais e logs brutos; validação sem ecoar valores | Procedimento, schema e suíte preexistente |

O procedimento agora define um evento por combinação relevante de agente, acesso e ação, proíbe inferir valores ausentes e distingue horário do evento de horário de coleta. O exemplo continua explicitamente fictício; não é apresentado como uso real.

## Bloqueio operacional exato — mantém parcial

Não foi disponibilizada nem conectada uma **fonte autorizada de eventos de auditoria de uso** (por exemplo, log nativo de autenticação/autorizações/ações da plataforma de acesso) para o escopo do repositório. Sem essa fonte, não é possível comprovar um evento observado com agente, acesso, instante e finalidade, nem avaliar a cobertura/retensão dos registros reais.

Por isso:

- nenhuma conta, permissão, sessão ou log real foi consultado;
- nenhum evento real foi inferido ou inventado;
- não se afirma que houve auditoria operacional nem que todos os acessos foram inventariados;
- a VTX-293 permanece parcial até que uma fonte autorizada possa ser consultada em modo somente leitura e o resultado seja sanitizado, com período, categorias cobertas, lacunas e contagens agregadas.

A pendência não autoriza criar conexão, conta, credencial ou permissão. Qualquer mudança de acesso continua sujeita a A2. Este PR não solicita nem executa tal mudança.

## Testes e validação

- Ampliado `tests/test_auditoria_acessos.py` para verificar diretamente a correlação agente → acesso → timestamp UTC → finalidade e o contrato para evento negado/falho.
- Os testes anteriores do schema e do validador permanecem no conjunto integral.
- Testes locais não executados nesta sessão: a alteração foi preparada pela integração GitHub, sem checkout Python/Ruff local.
- Solicita-se CI integral na HEAD exata; o job `qualidade` executa `uv run --locked python scripts/gerar_roadmap.py` e exige `git diff --exit-code -- knowledge/ROADMAP.md`.

## Backlog e ROADMAP

- `backlog/2026-12-15.yaml` registra VTX-293 como `em andamento`, com a pendência operacional acima; não promove conclusão sem evidência.
- `knowledge/ROADMAP.md` não é editado manualmente. Como a tarefa continua pendente, a saída gerada deve permanecer a mesma; a paridade será comprovada pelo gerador oficial no job `qualidade` do CI.
- O mestre `backlog/projeto.yaml` e o contrato do backlog não exigem alteração para este status efetivo.

## Limites

Sem segredo, dado pessoal, log bruto, A2, custo, deploy, publicação, integração, criação/alteração/revogação de acesso ou mudança administrativa. Produtor não mescla e não habilita auto-merge.

Aguardar CI integral verde e revisão independente na HEAD exata.
