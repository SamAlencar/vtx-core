# VTX-154 — adaptador Supabase Storage preparado

Data: 15/12/2026

## Entrega

Adicionado `templates/api/src/armazenamento/supabase-adapter.ts`, adaptador da superfície de clientes `supabase-js` às portas de upload e download já existentes.

- Cliente autenticado: consulta membership e metadados sob RLS; reserva e libera cota pelas RPCs autenticadas.
- Cliente privilegiado: emite URL assinada somente depois da autorização e da reserva/consulta realizadas pelo cliente autenticado.
- Upload sem sobrescrita, bucket padrão `vtx-project-files`, chave UUID limitada ao namespace do projeto.
- URLs obrigatoriamente HTTPS; validade de download limitada a cinco minutos.
- Erros do provedor são normalizados sem propagar mensagens, corpos ou metadados sensíveis.
- Clientes são injetados pelo backend; o adaptador não lê ambiente, não cria clientes, não contém credenciais e não faz chamadas ao ser construído.

A suíte `templates/api/tests/supabase-adapter-vtx154.test.ts` cobre papéis de acesso, separação dos clientes, reserva/liberação, emissão de URLs, validade, URL insegura e normalização de falhas com clientes sintéticos.

## Integração e limites

O backend deve construir um cliente com JWT da sessão autenticada e outro cliente privilegiado exclusivamente server-side. `requestedBy` deve vir da sessão validada, nunca do corpo do cliente. O cliente privilegiado não pode ser exposto ao navegador. A URL assinada é segredo bearer: entregar somente ao solicitante autorizado e nunca registrar, persistir ou enviar à telemetria. O cliente deve enviar o cabeçalho `Content-Type` correspondente ao tipo validado pela aplicação; a assinatura do Supabase não substitui validação do conteúdo no backend.

Não foram criadas rotas HTTP nem ligada a aplicação piloto: isso depende do contrato de autenticação e do projeto de desenvolvimento identificado.

- Testes adicionados; execução local não alegada nesta sessão via API. Exigir CI integral verde na HEAD exata.
- Sem conexão Supabase/PostgreSQL, migração aplicada, pgTAP executado, upload/download real, checksum físico ou prova de persistência.
- Sem chaves, credenciais, conta, bucket remoto, custo, deploy, produção ou dado pessoal.
- Sem scheduler, worker ou reconciliação física automática.
- `knowledge/ROADMAP.md` permanece sob geração oficial; VTX-154 continua em andamento, sem alteração de posição/status.

## Bloqueio nomeado

1. **Projeto Supabase Free de desenvolvimento:** nome e `project_ref` ainda não informados. Necessários para configurar ambiente autorizado, aplicar migrações e executar pgTAP, RLS comportamental, concorrência e upload/download sintéticos reais. Credenciais devem ser configuradas diretamente no ambiente autorizado, nunca no chat.
2. **Projeto Cloudflare Pages:** nome exato ainda não informado; necessário apenas para validar posteriormente a aplicação hospedada. Não é requisito para validar persistência Supabase em dev.

VTX-154 permanece parcial até comprovação de persistência real no ambiente de desenvolvimento autorizado.
