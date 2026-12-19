# Armazenamento de arquivos grandes com custo zero inicial

> VTX-154 · Fase F13 · Infraestrutura · incremento técnico de 2026-12-15.
>
> Este documento compara limites públicos e define uma arquitetura de referência que não ativa serviços, não cria contas, buckets ou recursos e não autoriza gasto. O plano gratuito é um teto operacional, não uma garantia de disponibilidade nem uma licença para ultrapassar cotas.

## 1. Decisão técnica dentro do escopo

Para o MVP que já usa Supabase, manter o **Supabase Storage como primeira opção** enquanto os arquivos couberem nos limites do plano Free e a aplicação precisar de autorização integrada por RLS. A migração para armazenamento de objetos separado só deve ser considerada quando houver evidência de que os limites de arquivo, armazenamento ou tráfego impedem o caso de uso.

Cloudflare R2 é uma alternativa técnica de object storage com API S3 e franquia mensal gratuita para Standard, mas não é "custo zero garantido": exige ativação de uma assinatura R2 na conta Cloudflare, consumo de operações e armazenamento é contabilizado, e o uso acima das franquias é tarifado. Não criar assinatura nem bucket nesta tarefa.

| Critério | Supabase Storage Free | Cloudflare R2 Standard |
|---|---|---|
| Armazenamento incluído | 1 GB por organização | 10 GB-mês por mês |
| Tamanho máximo por arquivo | 50 MB no Free | 5 GiB em PUT simples; até 5 TiB via multipart (limite de upload publicado: 4,995 TiB) |
| Transferência de saída | 5 GB cacheada + 5 GB não cacheada no Free, compartilhados na organização | Egress para Internet sem tarifa |
| Operações | Não há franquia separada por operação publicada na tabela de Storage consultada | 1 milhão de operações Classe A e 10 milhões Classe B/mês |
| Upload retomável | TUS; recomendado para arquivos acima de 6 MB; blocos de 6 MiB na documentação do produto | Multipart; partes independentes e retomáveis, até 10.000 partes |
| Integração de autorização | Auth + políticas RLS do Supabase; cuidado: secret/service-role ignora RLS | S3-compatible; autorização e isolamento devem ser implementados na aplicação/credenciais |
| Criptografia em repouso | Verificar a configuração/termos do projeto e do provedor; não inferir controles contratuais | AES-256 gerenciado pelo provedor, automático; TLS em trânsito |
| Adequação inicial | Preferível para o MVP já baseado em Supabase, dentro das cotas | Alternativa para objetos grandes ou egress alto, somente após análise de custo e autorização |

**Atenção à unidade:** GB-mês do R2 mede armazenamento médio durante o ciclo, não um limite fixo de tamanho de arquivo. As franquias de operação são mensais. A franquia Free do Supabase é compartilhada pela organização e inclui banco, Storage e Functions na medição de egress; não multiplicar a cota pelo número de projetos.

## 2. Upload confiável e retomável

### Supabase Storage

- Usar upload padrão apenas para objetos pequenos e rede estável.
- Para arquivos acima de 6 MB ou rede instável, preferir o endpoint resumable baseado em TUS. A documentação recomenda TUS e informa URL de upload com validade de até 24 horas; se expirar, iniciar outra sessão.
- O tamanho global máximo do plano Free é 50 MB. Definir limites menores por bucket conforme tipo e necessidade, nunca confiar apenas no limite global.
- Preferir caminho imutável por versão/objeto. Evitar sobrescrita (upsert) como padrão: concorrência no mesmo caminho pode resultar em conflito ou substituição.

### Cloudflare R2

- PUT simples para objetos pequenos/médios (até 5 GiB por limite publicado); multipart para objetos grandes, paralelismo ou retomada.
- Multipart suporta até 10.000 partes; cada parte entre 5 MiB e 5 GiB. Persistir o identificador de upload e os ETags/identificadores das partes somente no estado da operação, sem expor credenciais.
- Concluir o multipart apenas após validar que todas as partes esperadas foram enviadas; abortar sessões incompletas por política de limpeza. A implementação precisa tratar retry idempotente e colisões de chave.

Não implementar upload real nesta tarefa: os protocolos acima são orientação arquitetural, não evidência de integração.

## 3. Identidade, deduplicação e integridade

- Separar **identidade lógica** do arquivo (projeto, objeto, versão) da chave física no storage. Não colocar nome de cliente, CPF, e-mail ou outro dado pessoal na chave.
- Calcular SHA-256 no servidor ou em processo confiável após o recebimento. Registrar tamanho em bytes, hash, MIME detectado, extensão declarada, autor lógico, instante e estado de validação.
- Deduplicação deve ser por hash **dentro do escopo de autorização**. Não revelar a um usuário que outro projeto/cliente já possui um hash igual. Uma chave global deduplicada pode criar canal lateral de existência; preferir namespace por tenant/projeto ou uma tabela de referência com RLS e autorização verificada antes de responder.
- Hash não substitui validação de conteúdo. Verificar assinatura/magic bytes, extensão permitida, tamanho, malware quando houver scanner aprovado e regras de negócio antes de disponibilizar o objeto.
- Usar chave imutável por versão. Para substituir um arquivo, criar nova versão e atualizar a referência lógica em transação; não sobrescrever silenciosamente o objeto anterior.
- A deduplicação pode reduzir bytes armazenados, mas exige contagem de referências e coleta de objetos sem referência. Não excluir objeto enquanto existir referência válida ou retenção legal/operacional.

### Incremento executável — deduplicação SHA-256 isolada por projeto

IndiceDeduplicacaoProjeto demonstra a regra de deduplicação em memória: calcula SHA-256 de conteúdo bytes e usa a chave composta (projeto_id, hash). Uma repetição no mesmo projeto é sinalizada como duplicada; o mesmo hash em outro projeto é registrado independentemente e não é reportado como duplicidade. O índice guarda somente hash e tamanho, não mantém o conteúdo binário e não persiste estado.

Este é um componente de domínio para testar a semântica de isolamento, não um adaptador de storage nem um controle de autorização. Não prova isolamento de banco/RLS, prevenção de canal lateral em uma API, persistência transacional, contagem de referências ou coleta de objetos. A integração deve autenticar e autorizar o projeto antes de consultar ou responder sobre qualquer hash.
## 4. Criptografia, acesso e backup

- Tráfego somente por HTTPS/TLS. Manter buckets privados por padrão; URLs assinadas curtas e geradas após autorização. Não registrar URL assinada, token, conteúdo, nome sensível ou chave em logs.
- No Supabase, usar JWT do usuário e RLS para autorização por projeto; a chave service_role ignora RLS e só pode existir no servidor, nunca em browser, prompt ou log.
- No R2, usar credenciais de escopo mínimo e separadas por ambiente. Não reutilizar credenciais de administração no cliente. A criptografia em repouso gerenciada pelo R2 é controle do provedor, não substitui gestão de acesso, política de retenção ou avaliação contratual.
- Backup não é sinônimo de replicação nem versionamento. Definir cópia independente da conta/provedor, retenção, teste de restauração e RPO/RTO medidos. O guia [Backup e restauração](../../knowledge/operacao/backup-e-restauracao.md) já determina que destino externo, retenção paga e infraestrutura adicional são A2; sem destino externo existente, registrar a limitação e não alegar backup externo operacional.
- Nunca incluir arquivos reais de cliente, modelos BIM privados, dumps, credenciais ou dados pessoais em fixtures, commits ou testes. Usar arquivos sintéticos.

## 5. Limites de alerta e parada antes de custo

A aplicação deve operar em modo **fail-closed**: não solicitar upgrade, não habilitar overage, não mudar plano e não criar serviço automaticamente.

| Sinal | Ação técnica antes de atingir o limite |
|---|---|
| 70% da cota mensal de armazenamento ou transferência | Aviso interno de capacidade; estimar tendência usando consumo observado, sem extrapolar como garantia |
| 85% da cota | Pausar novas cargas não essenciais; preservar leitura e exclusão autorizada |
| 95% da cota ou resposta de quota excedida | Bloquear novos uploads com erro explícito e recuperável; não tentar outro provedor automaticamente |
| Limite de tamanho por objeto excedido | Rejeitar antes do upload; orientar particionamento apenas se o provedor e o fluxo aprovados suportarem |
| Operações R2 próximas da franquia | Reduzir listagens/polls, usar paginação/cache e pausar tarefas não essenciais |
| Qualquer indicação de cobrança, overage ou upgrade | Interromper operação que possa gerar cobrança e escalar para decisão A2 do Samuel |

A função pura `vtx_ifc.armazenamento.calcular_limiar_alerta(uso_bytes, cota_bytes)` implementa os limiares determinísticos: retorna `None` abaixo de 70%, ou o maior limiar atingido entre 70, 85 e 95. A comparação é inteira, sem arredondamento; valores acima de 100% permanecem no nível crítico 95. A função valida tipos inteiros, rejeita booleanos, uso negativo e cota nula/negativa. Ela não lê telemetria, não consulta provedor e não bloqueia uploads por conta própria. O bloqueio operacional de uploads no fluxo de armazenamento não foi implementado neste incremento.

Percentuais são **limiares propostos de proteção**, não limites nativos dos provedores nem medições atuais. A função de cálculo está implementada e testada; telemetria, alertas, bloqueio no fluxo de upload e integração com provedores continuam fora deste incremento. A função pura avaliar_nova_carga(uso_bytes, cota_bytes, tamanho_upload_bytes) complementa a política com pré-validação determinística: informa bytes disponíveis, uso projetado, autorização booleana e limiar projetado. Rejeita carga que ultrapassaria a cota e também uso já acima dela. Não reserva espaço nem evita concorrência; autorização do projeto e reserva transacional continuam obrigatórias na integração. Não se deve armazenar métricas de uso que identifiquem titulares ou nomes de arquivos.

## 6. Regras para uma futura implementação

1. Definir cota lógica por organização/projeto menor que a cota externa, com reserva de margem para operações internas e crescimento.
2. Antes de aceitar upload, validar autorização, tipo, tamanho, cota lógica e espaço disponível observado.
3. Criar registro de upload pendente com identificador aleatório; armazenar o objeto em chave imutável e privada.
4. Receber em blocos retomáveis; validar checksum final, tamanho real e conteúdo.
5. Em transação, publicar referência lógica e contabilizar bytes apenas após validação. Em falha, manter estado recuperável e limpar temporários por rotina idempotente.
6. Registrar somente identificadores não sensíveis, bytes, hash, status, duração e código de falha. Não registrar URL assinada, credencial, conteúdo ou nome de arquivo sensível.
7. Implementar reconciliação periódica entre objetos e referências lógicas; qualquer exclusão deve respeitar autorização, retenção e referências.
8. Testar falha no meio do upload, repetição de parte, sessão expirada, colisão, checksum incorreto, quota excedida, usuário sem acesso e restauração de backup.

## 7. Fontes oficiais consultadas em 14/12/2026

- Supabase, [Storage pricing](https://supabase.com/docs/guides/storage/pricing): 1 GB no Free e medição de armazenamento.
- Supabase, [Storage upload limits](https://supabase.com/docs/guides/storage/uploads/file-limits): limite de 50 MB no Free.
- Supabase, [Bandwidth & Storage Egress](https://supabase.com/docs/guides/storage/serving/bandwidth): 5 GB cacheados + 5 GB não cacheados no Free.
- Supabase, [Resumable uploads](https://supabase.com/docs/guides/storage/uploads/resumable-uploads): TUS, recomendação acima de 6 MB e validade da sessão.
- Cloudflare, [R2 pricing](https://developers.cloudflare.com/r2/pricing/): franquias mensais e egress sem tarifa.
- Cloudflare, [R2 upload objects](https://developers.cloudflare.com/r2/objects/upload-objects/): PUT e multipart, partes e limites.
- Cloudflare, [R2 limits](https://developers.cloudflare.com/r2/platform/limits/): limites técnicos publicados.
- Cloudflare, [R2 data security](https://developers.cloudflare.com/r2/reference/data-security/): criptografia AES-256 em repouso e TLS em trânsito.

## 8. Protótipo de reserva concorrente em memória

`vtx_ifc.armazenamento.RegistroReservasMemoria` fornece uma referência executável
para reservar bytes de forma atômica dentro de um único processo. A operação
considera o uso informado pelo chamador mais as reservas ativas do mesmo projeto,
e rejeita novas reservas que ultrapassem a cota. `liberar(reserva_id)` encerra
uma reserva ativa e é idempotente para identificadores já liberados.

O bloqueio é local ao objeto/processo: não persiste reservas, não coordena
múltiplas instâncias, não confirma upload e não substitui transação/lock no banco.
O chamador deve manter a reserva durante a transferência e liberá-la ou reconciliá-la
em todos os caminhos de sucesso/falha. Não usar como enforcement de produção.

## 9. Limites e estado do aceite

Este incremento entrega comparação documental, arquitetura, política de parada antes de custo e cálculo puro/testado dos limiares de alerta. Não comprova desempenho, disponibilidade, segurança contratual, custo efetivo, upload retomável integrado, deduplicação persistente/operacional, isolamento em banco/RLS, criptografia de ponta a ponta, telemetria, bloqueio de upload, backup externo nem restauração real. Nenhuma conta, bucket, chave, serviço ou plano foi criado/alterado. A escolha de provedor para produção, gasto, overage, upgrade, retenção contratual ou uso de dados de cliente permanece fora do escopo e exige decisão humana aplicável.

## 10. Persistência Supabase preparada (VTX-154)

A migração templates/api/supabase/migrations/20261215010000_vtx154_storage.sql materializa metadados de projetos, membros, reservas de bytes e objetos com SHA-256. As quatro tabelas ativam e forçam RLS. A tabela de membros não permite autoinscrição: vínculos são provisionados pelo backend confiável. A leitura autenticada é limitada ao vínculo/projeto; escrita ocorre por funções SECURITY DEFINER que validam auth.uid() e papel owner/editor.

A reserva bloqueia a linha do projeto com FOR UPDATE, soma reservas pendentes ainda válidas e impede que bytes usados + reservados + solicitados ultrapassem a cota. A confirmação registra o objeto por hash dentro do projeto e contabiliza bytes somente quando o conteúdo ainda não existe; hashes repetidos no mesmo projeto retornam o objeto já registrado sem somar bytes novamente. A RPC de confirmação é executável apenas por `service_role`: o backend baixa o objeto privado, calcula SHA-256 e tamanho sobre os bytes e a RPC confere existência e tamanho em `storage.objects`. O cliente autenticado não pode chamar a confirmação. A liberação é idempotente. Reservas vencidas deixam de consumir capacidade mesmo antes da limpeza física.

O bucket vtx-project-files é privado e limitado a 50 MB por arquivo. Não há política de upload direto para authenticated: o fluxo é autorizar o membro, reservar a cota no banco e o backend (service_role) emitir a URL assinada de upload. Nenhuma chave ou URL assinada é armazenada no banco.

Teto de upload de 2 horas, decidido por Samuel em 2026-12-15: é a validade fixa do createSignedUploadUrl do Supabase, que não aceita prazo menor nem revogação individual do token. Reserva, expiração e limpeza foram revisadas de forma coordenada: a reserva de cota vive 2h15 (as 2h da URL mais 15 minutos para a confirmação confiável baixar os bytes, recalcular o SHA-256 e chamar a RPC), o teto da RPC de reserva no banco caiu de 24h para 2h15, e a expiração em lote só libera reservas vencidas, ou seja, depois da URL e da margem. A conferência do expiresAt admite 60 segundos de tolerância de relógio, sem ampliar a validade real do token. Risco residual aceito na decisão: quem obtém a URL pode enviar até 50 MB naquela chave aleatória, sem upsert, por até 2h; o content-type não é vinculado pelo provedor, e tamanho divergente do reservado é recusado na confirmação, deixando objeto órfão para a reconciliação física, que continua pendente de execução real.

Os testes Vitest cobrem o contrato textual da migração; não substituem execução PostgreSQL/RLS com dois usuários. A migração não foi aplicada e não há evidência de persistência real. Para completar: identificar/configurar o projeto dev Supabase e segredos fora do chat; aplicar a migração no dev; executar testes reais de RLS, concorrência e quota; integrar RPC/URLs assinadas; realizar upload/download sintético com checksum; reconciliar objetos físicos e metadados e registrar evidência sanitizada. A identificação do projeto Cloudflare Pages não é necessária para provar persistência no Supabase. Ver [evidência de persistência preparada](../evidencias/vtx-154-persistencia-supabase-2026-12-15.md). VTX-154 permanece parcial.

Endurecimento de 2026-12-17 (parcial nomeada): sondagem adversarial
sintética reproduziu fail-open na confirmação confiável mesclada
(`templates/api/src/armazenamento/confirmacao-confiavel.ts`) — a URL
configurada era prefixo livre e recebia a chave `service_role` até em
HTTP ou com credencial embutida, getter trocava chave/origem entre
validação e uso, o corpo era acumulado sem teto, identificador só de
hífens e content-type com CR/LF passavam, e a resposta da RPC fora do
contrato de uma linha era aceita com erro do provedor ecoado. Correção
no mesmo módulo (template api 1.11.2): leitura única e cópia de cada
campo da entrada, origem HTTPS validada (HTTP só em loopback local) sem
credencial/caminho/query, chamadas sem redirecionamento, UUID estrito,
content-type MIME até 160 caracteres, corpo medido em fluxo com o teto
de 50.000.000 bytes do bucket, erros normalizados sem eco e resposta da
RPC exatamente `{object_id: uuid, duplicado: boolean}`. Ver
[evidência do endurecimento da confirmação](../evidencias/vtx-154-endurecimento-confirmacao-2026-12-17.md).
VTX-154 permanece parcial: persistência e execução reais seguem
pendentes do projeto Supabase Free de desenvolvimento (dono Samuel).

Endurecimento de 2026-12-17 (parcial nomeada): sondagem adversarial
sintética reproduziu fail-open na URL assinada e no adaptador Supabase
mesclados (`templates/api/src/armazenamento/url-assinada.ts` e
`supabase-adapter.ts`) — getter trocava projeto/papel/chave/tamanho
entre validação e uso (autorizar um projeto e cunhar URL em outro,
`viewer` virando `owner`), URL assinada era aceita só pelo prefixo
`https://` (host vazio, credencial embutida, espaço e controle),
relógio injetado `NaN` desligava a conferência de validade de 2h,
content-type com CR/LF chegava ao provedor e nome de bucket livre era
passado ao cliente privilegiado. Correção nos mesmos módulos (template
api 1.11.3): leitura única e cópia de entrada, opções, dependências e
respostas; URL assinada só como URL HTTPS completa sem credencial
embutida, fragmento, espaço ou controle; relógio malformado falha
fechado antes de reservar ou cunhar; content-type MIME até 160
caracteres; bucket em padrão fechado; reserva recusada acima do teto
de 50.000.000 bytes do bucket. Ver
[evidência do endurecimento da URL assinada](../evidencias/vtx-154-endurecimento-url-assinada-2026-12-17.md).
Correção do revisor independente no mesmo PR: variantes do mesmo
mecanismo reproduzidas só com sintético — dot-segment (`..`/`%2e%2e`)
normalizado pelo parser para outro caminho, credencial vazia
(`https://@host`), fragmento vazio, controle C1/NBSP na URL e no
content-type entre aspas, registro do provedor em array com `role`
autorizando e getter trocando métodos dos clientes após a construção
do adaptador — fechadas nos mesmos módulos com regressões sintéticas;
a URL devolvida é o valor conferido, sem normalização.
VTX-154 permanece parcial: persistência e execução reais seguem
pendentes do projeto Supabase Free de desenvolvimento (dono Samuel).

Endurecimento de 2026-12-17 (parcial nomeada): sondagem sintética
reproduziu fail-open na camada SQL das migrações mescladas — a RPC de
reserva aceitava tamanho acima do teto de 50.000.000 bytes do bucket
quando chamada direto por `authenticated`, a confirmação aceitava
content-type só pelo comprimento (CR/LF passava), `metadata.size` sem
teto de dígitos estourava a conversão para `bigint`, as cinco funções
`SECURITY DEFINER` rodavam com `public` no `search_path`, o vínculo
era conferido sem travar a linha do membro e as tabelas não tinham
constraint de teto/padrão. Correção em migração aditiva
`20261217230000_vtx154_endurecimento_sql.sql` (template api 1.11.4),
sem editar as anteriores: constraints de tabela (tamanho, validade
2h15, cronologia, content-type MIME sem controle, chave UUID/UUID),
`search_path = pg_catalog` nas cinco funções, teto de tamanho na
reserva e na confirmação, `metadata.size` com 1 a 8 dígitos e trava
compartilhada no vínculo. Correção do revisor independente no
PR #735: constraint homônima fraca/não validada não vale pelo nome
(recriada com a definição exata), chave de objeto presa ao
`project_id` da linha, RLS/grants/políticas de tabela reafirmados
com política inesperada abortando a migração e bucket com limite
positivo. Follow-up nomeado do PR #735 (template api 1.11.5):
migração aditiva `20261218001000_vtx154_ambiente_divergente.sql`
fecha o ambiente pré-criado divergente (constraints inline
restantes recriadas com a definição exata; PK/FK/unique/coluna,
grant de tabela/coluna/execução, trigger/view e overload fora do
contrato abortam). Follow-up do PR #743 (template api 1.11.6):
migração aditiva `20261218004000_vtx154_dono_defaults_storage.sql`
fecha as variantes que a conferência anterior não alcançava — dono
cliente de tabela/função (isento na conferência de grants, podia
desligar RLS ou trocar o corpo da função), coluna fora do contrato
ou identity/generated, default divergente (reserva nascendo
committed, uso pré-carregado, id fixo), FK com ação, referência ou
deferrable divergentes, papel cliente com bypassrls/superuser ou
filiação a papel administrativo/`service_role` e política
permissiva de acesso direto em `storage.objects` (e
update/delete em `storage.buckets`) não provadamente restrita a
outro bucket abortam a migração. Follow-up do PR #748 (template api
1.11.7): migração aditiva
`20261218011000_vtx154_storage_expr_transitiva.sql` fecha a expressão
de política direta invertida ou com literal concatenado que passava
como restrita a outro bucket (só igualdade exata ou primeira
conjunção do `AND` de topo passa), a filiação transitiva a papel
administrativo/`service_role` ou com política direta,
`storage.objects`/`storage.buckets` sem RLS ou com dono cliente e
collation divergente nas colunas de texto; revisão do próprio PR
fechou ainda expressão ausente por comando (UPDATE/ALL sem `qual`),
collation não determinística default/do Storage e papel alcançável
administrativo ou dono; segunda revisão fechou ainda tipo
`citext`/`bpchar` em `bucket_id`/`id`, Storage particionado ou
com filha por herança e papel alcançável dono de schema/banco;
terceira revisão fechou ainda herança nas tabelas `vtx_storage`
e Storage como filha, rule de escrita, view dependente do
Storage e papel alcançável dono de função de trigger do Storage
ou de event trigger; quarta revisão fechou ainda view dependente
das tabelas `vtx_storage`, função `SECURITY DEFINER` fora do
contrato executável pelo cliente, tabela estrangeira em
`public`/`storage`, `bucket_id`/`id` generated/identity e papel
alcançável dono de função de trigger das tabelas `vtx_storage`
e trigger `SECURITY DEFINER` nessas tabelas com nome arbitrário
(bloqueio do revisor dedicado, comentário 7833463532); quinta
revisão fechou ainda função `SECURITY DEFINER` executável pelo
cliente citando o Storage com identificador entre aspas ou
`objects`/`buckets` sem qualificação via `search_path`
(bloqueio do revisor dedicado, comentário 7834542578), com
corpo normalizado e dependência catalogada em `pg_depend`;
sexta revisão fechou ainda comentário entre tokens, tabela
entre parênteses, concatenação dinâmica e escape Unicode na
inspeção textual dessas funções, com abortos fail-closed para
SQL dinâmico opaco; sétima revisão fechou ainda fragmentação
do nome em SQL dinâmico (`'stor' || 'age.objects'`, bloqueio
do revisor dedicado, comentário 7836384566) tratando SQL
dinâmico composto como opaco fail-closed; oitava revisão
fechou ainda SQL dinâmico parametrizado (`EXECUTE p_sql`,
bloqueio do revisor dedicado, comentário 7837100244) só
aceitando `execute` de literal estático, com `dblink` e
função alcançável por chamada privilegiada na mesma
conferência fail-closed; nona revisão fechou ainda
delimitador dentro de literal/comentário escondendo o
`execute` parametrizado da remoção por regex (aspas em
dollar-quote, `/*`/`--` em literal) e executor dinâmico sem
a palavra execute (`spi_*`, `eval`/`exec`,
`copy ... program`), com varredura lexical temporária
`pg_temp` removida ao fim da migração. Follow-up do PR #756
(template api 1.11.8): migração aditiva
`20261218084000_vtx154_secdef_restante.sql` fecha nome forjado
`vtx_storage_*` fora das cinco do contrato e schema fora de
`public` fora das candidatas, auxiliar alcançável a partir do
contrato/trigger, executor dinâmico restante
(`plpy.execute_plan`/`prepare`/`cursor`, `pg.spi.*`) e citado
entre aspas, barra em literal SQL comum e tag dollar não ASCII
escondendo `execute` parametrizado, comentário `#`/aspas
triplas/f-string dinâmica procedurais, filiação concedida a
`PUBLIC` e trigger `SECURITY DEFINER` do Storage fora do
schema `storage`, com varredura lexical v2 ciente da linguagem
e abortos fail-closed sem sobrebloquear função limpa, literal
comum nem `execute` estático. A revisão do PR #782 fechou na
mesma migração assinatura exata do contrato, trigger de
qualquer tabela como semente, f-string com aspas
duplas/triplas/rf, comentário do PL/R e do PL/V8, template
literal/aninhado, long string do Lua e executor por
indireção (`getattr(plpy, ...)`, `__import__`,
`loadstring`/`dofile`, `uplevel`, crase do PL/Perl).
Follow-up do PR #782 (template api 1.11.9): migração aditiva
`20261218103000_vtx154_referencia_restante.sql` fecha função
referenciada só por policy/view/rule/default (e constraint/
índice/cast/operador) sem trigger nem EXECUTE do cliente, que
não era semente da inspeção, e strings/comentários das demais
linguagens procedurais que escondiam o executor da varredura
(PL/Perl `q{}`/`qq{}`/`qw{}`/`qx{}`/`s///`/POD/heredoc, PL/Tcl
chaves e comentário `#` em posição de comando, PL/R raw string
e crase, PL/Ruby `%q{}`/`=begin`/heredoc, regex literal do
PL/V8), com varredura lexical v3 e executor sem parênteses
abortando fail-closed, sem sobrebloquear função limpa
referenciada, string/comentário comuns, divisão do PL/V8 nem
deslocamento `<<` de variável. A revisão do PR #794 fechou na
mesma migração referência catalogada restante (tipo/domínio,
estatística, publicação, suporte de índice, transform,
conversão, busca textual, aggregate/corpo SQL, FDW),
`q {}`/heredoc após `puts`/`.=`/append, `%x{}`/crase/
interpolação do PL/Ruby, interpolação `${\...}` do PL/Perl,
`::eval`/`::spi_*` e aspa dupla em chaves do PL/Tcl,
`Function(...)` sem `new`/`require` em template do PL/V8,
`load(...)` do Lua e `os.exec*`/`os.spawn*` do PL/Python, sem
sobrebloquear função anônima, interpolação comum nem literal
comum.
O follow-up do PR #794 fechou em
`20261218120000_vtx154_indirecao_restante.sql` referência
catalogada restante (aggregate, método de acesso,
collation, event trigger, servidor estrangeiro, linguagem,
opfamily, range, estatística comum, trigger,
configuração/mapa de busca textual) como semente e
executor por indireção (`instance_eval`/`spawn`/
`IO.popen`/`load`/`require` do PL/Ruby, `open` com pipe/
`do`/`require` do PL/Perl, `getattr(os, ...)` do
PL/Python, `import(...)` dinâmico/`apply(eval, ...)` do
PL/V8, `interp`/`namespace eval`/`apply` do PL/Tcl,
`source`/`pipe`/`.Call` do PL/R, `require`/`loadlib` do
Lua) com varredura v4, sem sobrebloquear bloco `do { }`,
`open` de leitura, import estático, `Reflect.apply` comum
nem literal comum.
A revisão do PR #800 corrigiu o inventário do template
(a migração nova faltava em `templates/INVENTARIO.json`, CI
vermelho real) e fechou na mesma migração variantes
restantes do mesmo mecanismo: `pg_ts_template` como
semente, `instance_eval { }`/`load(...)`/
`send(:system, ...)`/`Open3`/`fork` do PL/Ruby,
`do 'arquivo'`/`require Modulo` do PL/Perl,
`getattr(__builtins__, ...)`/`vars(os)`/`globals()[...]`
do PL/Python, `plv8.execute`/`find_function` do PL/V8,
`$interp eval`/`load`/`source`/`open |cmd` do PL/Tcl,
`dyn.load`/`sys.source`/`library` do PL/R e
`require 'modulo'`/`dofile 'arquivo'` do Lua, sem
sobrebloquear `send(:upcase, ...)`, `vars(obj)`,
`re.compile`, `plv8.elog` nem `open` de leitura.
A segunda revisão do PR #800 (rodada das 12:35,
sincronizada em união sobre a main pós-#799/#802) fechou na
mesma migração `send("system", ...)`/`method(:system)`/
`open("|cmd")` do PL/Ruby, `use Modulo`/`open` com modo
opaco do PL/Perl, `compile` solto/`__builtins__[...]`/
`locals()[...]`/`ctypes` do PL/Python,
`constructor.constructor`/`eval.call`/
`Reflect.construct(Function, ...)` do PL/V8, `slave eval`/
`namespace inscope`/`package require` do PL/Tcl,
`match.fun(...)`/`loadNamespace`/`.Internal` do
PL/R e `require[[...]]`/`load` como valor do Lua, sem
sobrebloquear `use strict`, `obj.compile`, `fn.call`
comum, `package present` nem literal comum.
A terceira revisão do PR #800 (rodada das 14:20, drenagem
pós-gitleaks, sincronizada em união sobre a main atual)
fechou na mesma migração `instance_exec`/`class_exec`/
`module_exec`, `load`/`require` com literal,
`require_relative` e `autoload` do PL/Ruby, `use` de
módulo minúsculo fora dos pragmas do PL/Perl, `os.fork` e
`__dict__`/`__getattribute__` de módulo executor do
PL/Python, `WebAssembly.compile`/`instantiate` do PL/V8,
`getFunction`/`library.dynam` do PL/R e
`getfenv`/`setfenv`/`debug.getregistry` do Lua, sem
sobrebloquear `use strict`/`warnings`/`feature`,
`__dict__` de objeto comum, `WebAssembly.validate`, `get`
comum nem `debug.traceback`.
A quarta revisão do PR #800 (rodada das 16:05, drenagem
sob teto WIP, sincronizada em união sobre a main atual;
vermelho despachado só de sandbox/mountinfo fora do
escopo) fechou na mesma migração `IO.read`/`File.read`
com pipe do PL/Ruby, `pty.fork`/`runpy`/`code.interact`
do PL/Python, `(eval)(...)`/`(0, eval)(...)` do PL/V8,
`after ... eval`/`coroutine ... eval` do PL/Tcl,
`.External2`/`.Call.graphics` do PL/R e `require` como
valor do Lua, sem sobrebloquear leitura de arquivo
comum, `obj.run_path`, `after 0 puts`, `pcall` comum nem
literal comum.
A quinta revisão do PR #800 (rodada das 16:35, drenagem
sob teto WIP) fechou na mesma migração
`RubyVM`/`ERB.new`/`Fiddle` do PL/Ruby, coderef opaco
`&$p`/`$p->()` do PL/Perl, `vars()[...]`/`sys.modules`/
`operator.attrgetter`/`methodcaller`/
`pickle`/`marshal.loads` do PL/Python,
`globalThis[...]`/`__proto__.constructor`/
`.constructor(...)` do PL/V8, `time`/`catch`/`try`/`if`
com script em variável e `{*}$p` em posição de comando
do PL/Tcl, `requireNamespace`/`attachNamespace`/
`getExportedValue`/`.Primitive` do PL/R e
`rawget(_G/_ENV, ...)`/`_G[...]`/`_ENV[...]` do Lua,
sem sobrebloquear método comum, `vars(obj)`,
`json.loads`, `constructor.name`, script entre chaves,
expansão de lista fora de posição de comando nem
literal comum.
A sexta revisão do PR #800 (rodada das 17:05, drenagem
sob teto WIP; vermelho despachado só de checkout/rede
do runner em `api`/`npm audit`, sem vulnerabilidade)
fechou na mesma migração `Kernel`/`Object.const_get`
e `send`/`method` com nome opaco do PL/Ruby, `&{$p}`/
`$$p()`/`fork` do PL/Perl,
`__subclasses__`/`__globals__`/`FunctionType`/
`multiprocessing`/`create_subprocess` do PL/Python,
`this[...]`/`getOwnPropertyDescriptor(globalThis)`/
`Reflect.get(this, ...)` do PL/V8, corpo em variável
em `after`/`foreach`/`while`/`for`/`proc`/`tailcall`/
`dict for` do PL/Tcl, `get`/`get0` com literal
executor do PL/R e `getmetatable(_G/_ENV)`/
`package.loaded[...]`/`debug.getmetatable` do Lua,
sem sobrebloquear objeto comum, `send(:upcase)`,
variável `$fork`, `asyncio.sleep`, `this.nome`, corpo
entre chaves, `get(nome)` nem literal comum.
A sétima revisão do PR #800 (rodada das 18:20,
drenagem sob teto WIP; vermelho despachado só de
`qualidade`/`ci-required` pelo gitleaks cross-branch,
fingerprints exatos já na main pós-#796) fechou na
mesma migração `instance_eval`/`class_eval`/`spawn`
com literal e `Module`/`Class.const_get` do PL/Ruby,
`fork` após atribuição/`return` do PL/Perl,
`os.posix_spawn`/`globals()`/`locals().get`/
`vars(sys)`/`getattr(sys, ...)`/`sys.__dict__`/
`exec_module`/`operator.call` do PL/Python,
`[eval]`/`[Function]`/`{f: eval}` como valor,
`fn['constructor'] (...)`,
`Object.values(globalThis)`/`WebAssembly.Module` do
PL/V8, corpo em variável em `coroutine`/
`try ... finally`/`fileevent`/`trace add`/
`dict map`/`lmap` e `interp invokehidden` do PL/Tcl,
`.C`/`.Fortran`/`eval.parent`/`unserialize`/
`readRDS`/`getAnywhere` do PL/R e
`package.searchers`/`loaders`/
`rawget(package.loaded, ...)`/
`debug.getlocal`/`setlocal` do Lua, sem
sobre-bloquear literal comum, objeto comum, variável
`$fork`, `sys.version`, função comum em array/objeto,
corpo entre chaves, `c(...)`, `serialize`/`saveRDS`
nem `package.path`.
A oitava revisão do PR #800 (rodada das 18:50,
drenagem sob teto WIP; HEAD despachada dirty atrás da
main pós-#806/#788, 0 checks, ressincronizada em união sem
reversão) fechou na mesma migração
`ObjectSpace.each_object`/`TracePoint.new`/
`define_method` opaco do PL/Ruby, `tie` com classe
opaca do PL/Perl, `breakpoint`/
`code.InteractiveInterpreter`/`InteractiveConsole`/
`CodeType`/`ProcessPoolExecutor`/`subprocess_exec` do
PL/Python, `setTimeout`/`setInterval` com string do
PL/V8, `bind` com script em variável do PL/Tcl,
`mget` com executor literal ou nome opaco e
`getS3method` opaco do PL/R e `string.dump` do Lua,
sem sobre-bloquear `define_method(:nome)`, `tie`
literal, `ThreadPoolExecutor`, `create_task`,
`setTimeout` com função, `bind` entre chaves,
`mget('nome')`, `getS3method` literal nem
`string.format`.
As migrações não foram
aplicadas. Ver
[evidência do endurecimento SQL](../evidencias/vtx-154-endurecimento-sql-2026-12-17.md).
VTX-154 permanece parcial: persistência e execução reais seguem
pendentes do projeto Supabase Free de desenvolvimento (dono Samuel).

Endurecimento de 2026-12-19 (parcial nomeada, template api 1.12.1):
sondagem só com sintético reproduziu URL assinada HTTPS bem-formada de
outro bucket/objeto sendo entregue na orquestração e no adaptador
(mesmo com `path` correto) e erro de dependência ecoado verbatim no
upload/autorizar/resolver. A URL aceita agora precisa apontar para a
chave pedida (últimos segmentos do caminho decodificados e sem caixa;
no adaptador, `<bucket>/<projeto>/<objeto>` com bucket exato e sem caixa só nos UUIDs), sem sufixo após a chave
nem chave só na query, e erros das dependências são normalizados sem
eco — só mensagens de domínio conhecidas e exatas atravessam. Host da
URL segue sem vínculo possível neste módulo, pois o adaptador não
conhece a origem configurada do cliente. Ver
[evidência da URL vinculada e dos erros sem eco](../evidencias/vtx-154-url-vinculada-erros-2026-12-19.md).
VTX-154 permanece parcial: persistência e execução reais seguem
pendentes do projeto Supabase Free de desenvolvimento (dono Samuel).

## 11. Limpeza física de órfãos implementada (VTX-154, 2026-12-17)

Objeto enviado pela URL assinada e nunca confirmado (abandono ou tamanho
divergente do reservado) permanece no bucket como órfão. O módulo
`templates/api/src/armazenamento/limpeza-orfaos.ts` fecha a parte executável
sem ambiente real: `planejarLimpezaOrfaos` cruza snapshots injetados de
objetos físicos, chaves com metadado lógico e reservas, e só candidata
órfão com chave no padrão `<uuid-projeto>/<uuid-objeto>`, sem metadado, sem
reserva `pending` ainda válida (URL de 2h + 15 min de margem) nem
`committed`, e com idade maior ou igual à retenção (mínimo forçado de 2h15,
padrão de 24h). Lote de até 250 por padrão e 1.000 no máximo; snapshot
malformado aborta o plano inteiro. `executarLimpezaOrfaos` remove somente
por dependência injetada do backend (`service_role`) e somente com
confirmação explícita — planejar é o dry-run padrão. Objeto já ausente é
sucesso idempotente; resposta fora do plano é recusada inteira.

A execução real contra um bucket continua pendente do projeto Supabase Free
de desenvolvimento ainda não identificado por Samuel, junto da persistência
real (migração aplicada, pgTAP, RLS comportamental, concorrência e
upload/download sintéticos). Ver
[evidência da limpeza de órfãos](../evidencias/vtx-154-limpeza-orfaos-2026-12-17.md).
VTX-154 permanece parcial.

Endurecimento de 2026-12-17 (parcial nomeada): sondagem adversarial sintética
reproduziu fail-open no módulo mesclado — getter trocando a chave do plano
entre validação e remoção removia chave fora do plano, mutação do array de
chaves pela dependência fazia a resposta declarar removida chave nunca
solicitada, metadado/reserva em caixa divergente da chave física não retinha
o objeto (UUID canônico é minúsculo) e tamanho absurdo passava com soma de
bytes fora do inteiro seguro. Correção no mesmo módulo: leitura única e
cópia de cada propriedade do snapshot/plano/opções, comparação de chaves sem
caixa (duplicidade só por caixa aborta), teto de 50.000.000 bytes por objeto
(limite do bucket na migração) no snapshot e no plano, e conjunto solicitado
fixado antes da chamada, com cópia do array para a dependência. Revisão
independente fechou variante do mesmo mecanismo: arrays do snapshot, do
plano e da resposta são lidos por índice com o `length` lido uma única
vez, nunca pelo iterador, para iterador divergente não esconder
metadado/reserva nem entregar lote acima de 1.000. Ver
[evidência do endurecimento](../evidencias/vtx-154-endurecimento-limpeza-orfaos-2026-12-17.md).
VTX-154 permanece parcial: persistência e execução reais seguem pendentes do
projeto Supabase Free de desenvolvimento (dono Samuel).
