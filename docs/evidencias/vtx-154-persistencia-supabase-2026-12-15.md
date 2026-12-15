# Evidência VTX-154 — persistência Supabase preparada, sem ativação

Data: 2026-12-15

## Escopo deste incremento

- Migração versionada para metadados de projetos, membros, reservas e objetos.
- RLS habilitada e forçada nas quatro tabelas; leitura autenticada limitada aos vínculos de projeto.
- Escritas por funções transacionais com SECURITY DEFINER, validação de auth.uid() e papel owner/editor.
- Reserva de bytes com bloqueio da linha do projeto (FOR UPDATE), soma de reservas pendentes não expiradas e rejeição acima da cota.
- Deduplicação por SHA-256 dentro do projeto; bytes usados aumentam apenas para conteúdo novo.
- Bucket vtx-project-files privado, com limite de 50 MB por objeto e sem upload direto autenticado que contorne a reserva.
- Testes Vitest para o contrato SQL e para o caminho servidor-servidor de confirmação: cliente sem EXECUTE, download do objeto privado, tamanho real e SHA-256 calculado sobre os bytes.

## Arquivos

- templates/api/supabase/migrations/20261215010000_vtx154_storage.sql
- templates/api/tests/migracao-armazenamento-vtx154.test.ts
- docs/operacao/armazenamento-arquivos-grandes.md
- docs/evidencias/vtx-154-persistencia-supabase-2026-12-15.md

## Correção do bloqueio de confirmação direta\n\nA função `vtx_storage_confirmar_upload` não concede mais EXECUTE a `authenticated`, `anon` ou `public`; somente `service_role` pode chamá-la. O backend confiável deriva `requestedBy` da identidade já autenticada, baixa o objeto do bucket privado, calcula tamanho e SHA-256 sobre os bytes recebidos e só então invoca a RPC. A migração também confere a existência da linha em `storage.objects`, o bucket esperado e a igualdade entre tamanho físico, reserva e tamanho verificado pelo backend. Chaves e credenciais permanecem exclusivamente no ambiente servidor.\n\nTestes com `fetch` simulado cobrem hash/tamanho calculados, objeto ausente, falha de leitura e chave inválida; não fazem conexão remota.\n\n## Verificação e reconciliação

Os testes estáticos entram no CI do PR. Não foi executado PostgreSQL/Supabase real. A migração não foi aplicada a projeto remoto ou produção; nenhum upload, download, URL assinada, leitura de quota real ou reconciliação com objetos físicos foi executado. Nenhuma chave foi solicitada, enviada ou usada e nenhum dado pessoal foi utilizado.

## O que falta para evidência de persistência real

1. Identificar o projeto Supabase de desenvolvimento já criado (nome e project_ref) e confirmar que é dev, não produção. O identificador deve ser configurado no ambiente autorizado, não precisa ser enviado neste chat.
2. Configurar segredos fora do chat no ambiente restrito: URL do projeto e credencial de servidor adequada ao fluxo escolhido. Nunca versionar nem colar valores em PR, log ou conversa.
3. Aplicar a migração somente no projeto dev e confirmar o bucket privado e o limite de 50 MB.
4. Executar testes PostgreSQL/RLS com dois usuários sintéticos e dois projetos: leitura cruzada negada, viewer sem permissão de reserva, owner/editor autorizado, concorrência no limite, expiração/liberação e confirmação idempotente.
5. Integrar as RPCs ao backend e emitir URLs assinadas somente após autorização e reserva.
6. Executar upload/download sintético real no bucket privado, validar SHA-256 e testar falha/retomada.
7. Implementar limpeza de objetos órfãos e reconciliar periodicamente objetos físicos, metadados e bytes contabilizados.
8. Registrar evidência sanitizada com ambiente dev, versão da migração, resultados, bytes e hashes sintéticos, sem segredos, nomes de arquivos ou dados pessoais.

O nome do projeto Cloudflare Pages não bloqueia a prova de persistência Supabase; Pages só será necessário para validar a aplicação hospedada. Não criar conta, projeto ou recurso Cloudflare nesta etapa.

## Limites

A migração é artefato versionado, não foi aplicada. O bucket só será criado quando ela for aplicada. A confirmação agora exige caminho servidor-servidor com verificação dos bytes e RPC restrita a `service_role`; a integração completa do fluxo de reserva/URL assinada à API, aplicação da migração no dev e reconciliador físico ainda não foram implementados. VTX-154 permanece parcial/em andamento.
