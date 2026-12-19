# Changelog — template api

## 1.12.1 — 2026-12-19

- Endurecimento fail-closed da URL assinada VTX-154 (parcial nomeada): a URL entregue precisa apontar para a chave pedida (últimos segmentos do caminho decodificados e sem caixa; no adaptador Supabase, `<bucket>/<projeto>/<objeto>`), recusando URL de outro bucket/objeto mesmo com `path` correto, sufixo após a chave e chave só na query, bucket exato (sem caixa só nos UUIDs), sem sobrebloquear o prefixo do provedor nem chave em caixa alta; erros de autorizar/reservar/emitir/resolver são normalizados sem eco, atravessando só mensagens de domínio conhecidas e exatas. Persistência real continua pendente do projeto Supabase de desenvolvimento (Samuel).

## 1.12.0 — 2026-12-19

- Método de integração 1 PR por vez no `AGENTS.md` do esqueleto: produção em paralelo em áreas disjuntas, pacotes
  inteiros prontos sem abrir PR, só 1 PR aberto por vez por
  repositório sobre a branch principal atual, orquestrador
  controlando a vaga, revisão independente e CI verde na HEAD
  exata (decisões de Samuel em 2026-12-19; fonte canônica: SOP
  entre agentes, §4.1, no `vtx-core`).
- Impacto em projetos já gerados: nenhum arquivo é alterado
  automaticamente; copiar a seção nova para o `AGENTS.md` do
  projeto manualmente na próxima sincronização de regras.

## 1.11.10 — 2026-12-18

- Follow-up do PR #794 (VTX-154, parcial nomeada): migração aditiva `20261218120000_vtx154_indirecao_restante.sql` fecha referência catalogada restante (aggregate, método de acesso, collation, event trigger, servidor estrangeiro, linguagem, opfamily, range, estatística comum, trigger, configuração/mapa de busca textual) como semente da inspeção e executor por indireção (`instance_eval`/`spawn`/`IO.popen`/`load`/`require` do PL/Ruby, `open` com pipe/`do`/`require` do PL/Perl, `getattr(os/subprocess/pty, ...)` do PL/Python, `import(...)` dinâmico/`apply(eval, ...)` do PL/V8, `interp`/`namespace eval` e `apply` do PL/Tcl, `source`/`pipe`/`.Call`/`.External` do PL/R, `require`/`loadlib` do Lua) abortando fail-closed com varredura v4, sem sobrebloquear bloco `do { }`, `open` de leitura, `getattr` comum, import estático, `Reflect.apply` comum, `namespace current` nem literal comum. Migração não aplicada; persistência real continua pendente do projeto Supabase de desenvolvimento (Samuel).
  Revisão do PR #800 na mesma migração: inventário do template corrigido (a migração nova faltava em `templates/INVENTARIO.json`) e variantes restantes do mesmo mecanismo abortando fail-closed — `pg_ts_template` como semente, `instance_eval { }`/`load(...)`/`send(:system, ...)`/`Open3`/`fork` do PL/Ruby, `do 'arquivo'`/`require Modulo` do PL/Perl, `getattr(__builtins__, ...)`/`vars(os)`/`globals()[...]` do PL/Python, `plv8.execute`/`find_function` do PL/V8, `$interp eval`/`load`/`source`/`open |cmd` do PL/Tcl, `dyn.load`/`sys.source`/`library` do PL/R e `require 'modulo'`/`dofile 'arquivo'` do Lua — sem sobrebloquear `send(:upcase, ...)`, `vars(obj)`, `re.compile`, `plv8.elog` nem `open` de leitura.
  Segunda revisão do PR #800 na mesma migração (rodada das 12:35, união sobre a main pós-#799/#802): `send("system", ...)`/`method(:system)`/`open("|cmd")` do PL/Ruby, `use Modulo`/`open` com modo opaco do PL/Perl, `compile` solto/`__builtins__[...]`/`locals()[...]`/`ctypes` do PL/Python, `constructor.constructor`/`eval.call`/`Reflect.construct(Function, ...)` do PL/V8, `slave eval`/`namespace inscope`/`package require` do PL/Tcl, `match.fun(...)`/`loadNamespace`/`.Internal` do PL/R e `require[[...]]`/`load` como valor do Lua também abortam fail-closed, sem sobrebloquear `use strict`, `obj.compile`, `fn.call` comum nem `package present`.

## 1.11.9 — 2026-12-18

- Follow-up do PR #782 (VTX-154, parcial nomeada): migração aditiva `20261218103000_vtx154_referencia_restante.sql` fecha os escapes nomeados na revisão — função fora do contrato referenciada só por policy/view/rule/default (e constraint/índice/cast/operador) sem trigger nem EXECUTE do cliente vira semente da inspeção pela referência catalogada em `pg_depend`, e a varredura lexical v3 consome strings/comentários das demais linguagens procedurais (PL/Perl `q{}`/`qq{}`/`qw{}`/`qx{}`/`qr{}`/`m//`/`s///`/`tr///`, POD e heredoc; PL/Tcl chaves, comentário `#` em posição de comando e substituição `[comando]`; PL/R raw string e crase; PL/Ruby `%q{}`/`%Q{}`, `=begin`/`=end` e heredoc; regex literal do PL/V8), com executor sem parênteses do PL/Perl/PL/Ruby/PL/Tcl, `system`/`shell` do PL/R, `os.execute`/`io.popen` do Lua, `os.system`/`subprocess` do PL/Python e `new Function`/`require` do PL/V8 abortando fail-closed, sem sobrebloquear função limpa referenciada, string/comentário comuns, divisão do PL/V8 nem deslocamento `<<` de variável. Revisão do PR #794 na mesma migração: referência catalogada restante (tipo/domínio, estatística, publicação, suporte de índice, transform, conversão, busca textual, aggregate/corpo SQL, FDW), `q {}`/heredoc após `puts`/`.=`/append, `%x{}`/crase/interpolação do PL/Ruby, interpolação do PL/Perl, `::eval`/`::spi_*` e aspa dupla em chaves do PL/Tcl, `Function(...)` sem `new`/`require` em template do PL/V8, `load(...)` do Lua e `os.exec*`/`os.spawn*` do PL/Python também abortam, sem sobrebloquear função anônima nem interpolação/literal comuns. Migração não aplicada; persistência real continua pendente do projeto Supabase de desenvolvimento (Samuel).

## 1.11.8 — 2026-12-18

- Follow-up do PR #756 (VTX-154, parcial nomeada): migração aditiva `20261218084000_vtx154_secdef_restante.sql` fecha variantes restantes da inspeção de função SECURITY DEFINER — nome forjado `vtx_storage_*` fora das cinco do contrato e schema fora de `public` fora das candidatas, auxiliar alcançável a partir do contrato/trigger, executor dinâmico restante (`plpy.execute_plan`/`prepare`/`cursor`, `pg.spi.*`, `execute_plan`) e citado como identificador entre aspas, barra em literal SQL comum e tag de dollar-quote não ASCII escondendo `execute` parametrizado, comentário `#`/aspas triplas/f-string dinâmica de linguagem procedural, filiação concedida a `PUBLIC` e trigger SECURITY DEFINER em `storage.objects`/`buckets` com função fora do schema `storage`; varredura lexical v2 ciente da linguagem, abortos fail-closed sem sobrebloquear função limpa, literal comum nem `execute` de literal estático. Migração não aplicada; persistência real continua pendente do projeto Supabase de desenvolvimento (Samuel). Revisão do PR #782 na mesma migração: assinatura exata do contrato, trigger de qualquer tabela como semente, f-string com aspas duplas/triplas/rf, comentário do PL/R e do PL/V8, template literal/aninhado, long string do Lua e executor por indireção abortam fail-closed.

## 1.11.7 — 2026-12-18

- Follow-up do PR #748 (VTX-154, parcial nomeada): migração aditiva `20261218011000_vtx154_storage_expr_transitiva.sql` fecha variantes fora da HEAD mesclada — expressão de política direta do Storage invertida (`= false`) ou com literal concatenado passava como restrita a outro bucket, filiação transitiva a papel administrativo/`service_role` ou a papel com política direta escapava, `storage.objects`/`storage.buckets` sem RLS ou com dono cliente tornavam a política irrelevante e collation divergente mudava igualdade de status/papel/SHA-256; tudo aborta, sem sobrebloquear política de outro bucket como igualdade exata ou primeira conjunção do `AND`; revisão do próprio PR fechou ainda expressão ausente por comando, collation não determinística default/do Storage e papel alcançável administrativo ou dono; segunda revisão fechou tipo citext/bpchar em bucket_id/id, Storage particionado/com filha e papel alcançável dono de schema/banco; terceira revisão fechou herança nas tabelas vtx_storage e Storage como filha, rule de escrita, view dependente do Storage e papel alcançável dono de função de trigger do Storage ou de event trigger; quarta revisão fechou view dependente das tabelas vtx_storage, função SECURITY DEFINER fora do contrato executável pelo cliente, tabela estrangeira em public/storage, bucket_id/id generated/identity e papel alcançável dono de função de trigger das tabelas vtx_storage e trigger SECURITY DEFINER nessas tabelas com nome arbitrário (bloqueio do revisor dedicado); quinta revisão fechou função SECURITY DEFINER executável pelo cliente citando o Storage com identificador entre aspas ou objects/buckets sem qualificação via search_path (bloqueio do revisor dedicado, comentário 7834542578), com corpo normalizado e dependência catalogada em pg_depend; sexta a oitava revisões fecharam comentário entre tokens/concatenação dinâmica/escape Unicode, fragmentação em SQL dinâmico (bloqueio 7836384566) e SQL dinâmico parametrizado (bloqueio 7837100244); nona revisão fechou delimitador dentro de literal/comentário escondendo o execute parametrizado e executor dinâmico sem a palavra execute (spi_*, eval/exec, copy program), com varredura lexical temporária pg_temp. Migração não aplicada; persistência real continua pendente do projeto Supabase de desenvolvimento (Samuel).

## 1.11.6 — 2026-12-18

- Follow-up do PR #743 (VTX-154, parcial nomeada): migração aditiva `20261218004000_vtx154_dono_defaults_storage.sql` fecha variantes do ambiente pré-criado divergente que a conferência anterior não alcançava — tabela/função de dono cliente ou tipo/persistência divergente, coluna fora do contrato ou identity/generated, default divergente (reserva nascendo committed, uso pré-carregado, id fixo), FK com ação/referência/deferrable divergentes, papel cliente com bypassrls/superuser ou filiação administrativa e política permissiva de acesso direto em `storage.objects`/`storage.buckets` não restrita a outro bucket abortam. Migração não aplicada; persistência real continua pendente do projeto Supabase de desenvolvimento (Samuel).

## 1.11.5 — 2026-12-18

- Follow-up do PR #735 (VTX-154, parcial nomeada): migração aditiva `20261218001000_vtx154_ambiente_divergente.sql` fecha o ambiente pré-criado divergente — constraints inline restantes (cota/uso, papel, status, cronologia, SHA-256) recriadas com a definição exata e abortando em PK/FK/unique/coluna divergente, grant de tabela/coluna ou de execução fora do contrato (inclusive `proacl` nulo, que é execute para public), trigger/view inesperados e overload das funções `vtx_storage_*`. Migração não aplicada; persistência real continua pendente do projeto Supabase de desenvolvimento (Samuel).

## 1.11.4 — 2026-12-17

- Endurecimento fail-closed da camada SQL VTX-154 em migração aditiva `20261217230000_vtx154_endurecimento_sql.sql`: constraints de tabela para tamanho até 50.000.000 bytes, validade da reserva até 2h15, content-type MIME sem controle e chave UUID/UUID; as cinco funções `SECURITY DEFINER` com `search_path = pg_catalog`; reserva e confirmação recusando tamanho acima do teto do bucket; `metadata.size` com 1 a 8 dígitos antes da conversão; trava compartilhada na linha do vínculo; correção do revisor recria constraints homônimas com a definição exata, prende a chave ao projeto da linha e reafirma RLS/grants/políticas. Migração não aplicada; persistência real continua pendente do projeto Supabase de desenvolvimento.

## 1.11.3 — 2026-12-17

- Endurecimento fail-closed da URL assinada e do adaptador Supabase VTX-154: leitura única e cópia de entrada, opções, dependências e respostas (getter que troca valor entre validação e uso não muda projeto, papel, chave nem tamanho), URL assinada só como URL HTTPS completa sem credencial embutida, fragmento, espaço ou controle, relógio injetado malformado falha fechado antes de reservar ou cunhar, content-type MIME até 160 caracteres, nome de bucket em padrão fechado e reserva recusada acima do teto de 50.000.000 bytes do bucket. Persistência real continua pendente do projeto Supabase de desenvolvimento.

## 1.11.2 — 2026-12-17

- Endurecimento fail-closed da confirmação confiável VTX-154: leitura única e cópia de cada campo da entrada (getter que troca valor entre validação e uso não muda origem nem chave), chave `service_role` só para a origem HTTPS configurada (HTTP apenas em loopback local, sem credencial/caminho/query na URL, sem seguir redirecionamento), UUID estrito, content-type MIME até 160 caracteres, corpo medido em fluxo com o teto de 50.000.000 bytes do bucket, erros do provedor normalizados sem eco e resposta da RPC exatamente uma linha `{object_id: uuid, duplicado: boolean}`. Persistência real continua pendente do projeto Supabase de desenvolvimento.

## 1.11.1 — 2026-12-17

- Endurecimento fail-closed da limpeza de órfãos VTX-154: leitura única e cópia de cada propriedade do snapshot/plano/opções (getter que troca valor entre validação e uso não muda plano nem remoção), comparação de chaves sem caixa (metadado/reserva em outra caixa retém; duplicidade só por caixa aborta), teto de 50.000.000 bytes por objeto no snapshot e no plano e conjunto solicitado fixado antes da chamada, com cópia do array para a dependência. Execução real e persistência continuam pendentes do projeto Supabase de desenvolvimento.

## 1.11.0 — 2026-12-17

- Limpeza física de órfãos VTX-154: `src/armazenamento/limpeza-orfaos.ts` planeja candidatos a partir de snapshots injetados (dry-run por padrão; retenção mínima de 2h15 alinhada ao teto de upload de 2h + margem de confirmação, padrão de 24h; lote até 1.000) e executa a remoção somente com confirmação explícita pela dependência do backend `service_role`, de forma idempotente e fail-closed. Execução real e persistência continuam pendentes do projeto Supabase de desenvolvimento.

## 1.10.0 — 2026-12-15

- Upload assinado Supabase habilitado com teto de 2 horas (decisão de Samuel em 2026-12-15): emissão pelo cliente privilegiado com upsert desligado, validade pedida exata de 7.200 s e reserva de cota coordenada de 2h15 (URL + 15 min de confirmação), com migração aditiva apertando o teto da RPC de reserva de 24h para 2h15. Download segue em até 5 minutos. Persistência real continua pendente do projeto Supabase de desenvolvimento.

## 1.9.0 — 2026-12-15

- Ciclo de vida do cliente (VTX-256): `docs/suporte.md` completo (canal, SLA, severidade, manutenção técnica) e novo `docs/checklist-encerramento.md` cobrindo acessos, dados e código; ambos obrigatórios para perfil cliente no validador de contratos.
- Para projetos existentes, copiar e adaptar os documentos manualmente; nenhum projeto gerado é atualizado automaticamente.

## 1.8.0 — 2026-12-15

- Adicionado adaptador Supabase Storage para membership/RLS, reserva/liberação e download assinado com cliente privilegiado isolado. Upload assinado permanece fail-closed: a validade fixa de 2 horas do Supabase excede o teto de 10 minutos da orquestração; testes sintéticos e evidência registram o bloqueio. Conexão e persistência reais permanecem pendentes.

## 1.7.0 — 2026-12-15

- Adicionada configuração Supabase local e ensaio pgTAP para o contrato de armazenamento VTX-154: tabelas, RLS forçada, bucket privado, políticas e privilégios das RPCs. A execução PostgreSQL real permanece pendente.

## 1.6.0 — 2026-12-15

- Normalizada a falha ao ler propriedades `error`/`data` de envelopes RPC não-JSON (getters/proxies), com testes mockados e sem expor exceções internas.

## 1.5.0 — 2026-12-15

- Rejeitada resposta RPC nula ou não-objeto no adaptador de expiração, com erro controlado e testes mockados.

## 1.4.0 — 2026-12-15

- Adicionado adaptador server-side injetável para chamar a RPC de expiração limitada de reservas, com validação de limite e resposta. Sem cliente Supabase, agendamento ou execução automática.

## 1.3.0 — 2026-12-15

- Adicionada migração preparatória para expiração limitada de reservas pendentes em lotes, com teste estrutural dedicado. Aplicação e validação PostgreSQL permanecem pendentes em ambiente dev autorizado.

## 1.2.0 — 2026-12-15

- Adicionado `docs/suporte.md` com contrato condicional para perfil cliente, critérios de canal, escopo, SLA e encerramento.
- Para projetos existentes, copiar e adaptar o documento manualmente; nenhum projeto gerado é atualizado automaticamente.
