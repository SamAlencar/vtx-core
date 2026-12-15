# Evidência VTX-154 — persistência Supabase preparada, sem ativação

Data: 2026-12-15

## Escopo deste incremento

- Migração versionada para metadados de projetos, membros, reservas e objetos.
- RLS habilitada e forçada nas quatro tabelas; leitura autenticada limitada aos vínculos de projeto.
- Escritas por funções transacionais com SECURITY DEFINER, validação de auth.uid() e papel owner/editor.
- Reserva de bytes com bloqueio da linha do projeto (FOR UPDATE), soma de reservas pendentes não expiradas e rejeição acima da cota.
- Confirmação idempotente por SHA-256 dentro do projeto; bytes usados aumentam apenas para conteúdo novo.
- Bucket vtx-project-files privado, com limite de 50 MiB por objeto e sem upload direto autenticado que contorne a reserva.
- Testes Vitest estáticos para o contrato SQL, RLS e cota.

## Arquivos

- templates/api/supabase/migrations/20261215010000_vtx154_storage.sql
- templates/api/tests/migracao-armazenamento-vtx154.test.ts
- docs/operacao/armazenamento-arquivos-grandes.md
- docs/evidencias/vtx-154-persistencia-supabase-2026-12-15.md

## Verificação e reconciliação

Os testes estáticos entram no CI do PR. Não foi executado PostgreSQL/Supabase real. A migração não foi aplicada a projeto remoto ou produção; nenhum upload, download, URL assinada, leitura de quota real ou reconciliação com objetos físicos foi executado. Nenhuma chave foi solicitada, enviada ou usada e nenhum dado pessoal foi utilizado.

## O que falta para evidência de persistência real

1. Identificar o projeto Supabase de desenvolvimento já criado (nome e project_ref) e confirmar que é dev, não produção. O identificador deve ser configurado no ambiente autorizado, não precisa ser enviado neste chat.
2. Configurar segredos fora do chat no ambiente restrito: URL do projeto e credencial de servidor adequada ao fluxo escolhido. Nunca versionar nem colar valores em PR, log ou conversa.
3. Aplicar a migração somente no projeto dev e confirmar o bucket privado e o limite de 50 MiB.
4. Executar testes PostgreSQL/RLS com dois usuários sintéticos e dois projetos: leitura cruzada negada, viewer sem permissão de reserva, owner/editor autorizado, concorrência no limite, expiração/liberação e confirmação idempotente.
5. Integrar as RPCs ao backend e emitir URLs assinadas somente após autorização e reserva.
6. Executar upload/download sintético real no bucket privado, validar SHA-256 e testar falha/retomada.
7. Implementar limpeza de objetos órfãos e reconciliar periodicamente objetos físicos, metadados e bytes contabilizados.
8. Registrar evidência sanitizada com ambiente dev, versão da migração, resultados, bytes e hashes sintéticos, sem segredos, nomes de arquivos ou dados pessoais.

O nome do projeto Cloudflare Pages não bloqueia a prova de persistência Supabase; Pages só será necessário para validar a aplicação hospedada. Não criar conta, projeto ou recurso Cloudflare nesta etapa.

## Limites

A migração é artefato versionado, não foi aplicada. O bucket só será criado quando ela for aplicada. A confirmação de metadados pressupõe que o backend já verificou upload e checksum. RPCs ainda não foram integradas à API, URLs assinadas e reconciliador físico ainda não foram implementados. VTX-154 permanece parcial/em andamento.
