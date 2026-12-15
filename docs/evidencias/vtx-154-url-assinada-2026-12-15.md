# Evidência VTX-154 — orquestração preparatória de URL assinada

Data: 2026-12-15  
Base: `60a87009a9462d4edc9892042a0ffe72c6be34dc`

## Incremento

- Adiciona `prepararUploadAssinado`, função server-side com dependências injetadas.
- Ordem obrigatória: identidade autenticada fornecida pelo backend → autorização do projeto → reserva de bytes → geração de chave UUID opaca no namespace do projeto → pedido de URL assinada.
- Solicita validade de 600 segundos e rejeita URL que não seja HTTPS ou cujo vencimento exceda dez minutos.
- Reserva também recebe TTL de 600 segundos; se a emissão falhar, tenta liberar a reserva. Se a liberação falhar, reporta explicitamente a pendência e a expiração no banco limita sua duração.
- Não permite sobrescrita (`upsert: false`); não persiste nem registra URL/token.

## Testes

Arquivo: `templates/api/tests/url-assinada-vtx154.test.ts`.

Cobertura com funções simuladas: ordem autorização/reserva/assinatura; bloqueio antes de reserva em caso de autorização negada; validade e HTTPS; liberação após falha de emissão; falha de limpeza; tamanho inválido. Nenhum fetch, SDK ou serviço externo é usado.

## Limites e riscos remanescentes

Este é um contrato de orquestração e não um adaptador Supabase. Nenhuma migração foi aplicada; nenhum serviço foi conectado; não há credencial, bucket, upload ou URL real. O adaptador futuro só poderá ser conectado após comprovar que o provedor realmente respeita a validade solicitada de até dez minutos. Se a API do provedor oferecer validade fixa superior, esta função rejeitará a resposta e liberará a reserva; não se deve afirmar validade curta sem essa evidência.

O chamador deve obter `requestedBy` exclusivamente da sessão validada no backend, nunca do corpo do cliente, e entregar a URL assinada somente ao usuário autorizado, sem logging. A confirmação confiável já preparada no incremento anterior permanece separada.

VTX-154 permanece parcial. Sem produção, deploy, A2, custo, chaves, dados pessoais ou serviço externo. Produtor não mescla.
