# Evidência VTX-154 — download assinado após autorização

Data: 2026-12-15
Base exata: 3b42016298c19690797538382240d65e2136a4b4

## Incremento

- Acrescenta `prepararDownloadAssinado` ao módulo de orquestração de URLs temporárias.
- Valida UUIDs de projeto, usuário autenticado e objeto antes de qualquer dependência.
- Exige autorização de leitura antes de consultar metadados, evitando consulta/assinatura para solicitante não autorizado.
- Confere que a chave física resolvida pertence ao namespace do projeto solicitado.
- Solicita URL HTTPS de leitura com validade máxima de 300 segundos e rejeita resposta do provedor fora desse contrato.
- Normaliza falha de emissão sem propagar detalhes internos.
- Não registra nem persiste a URL; o chamador continua responsável por entregá-la somente à sessão autorizada.

## Testes adicionados

Arquivo: `templates/api/tests/url-assinada-vtx154.test.ts`.

Cobertura sintética: ordem autorização → resolução → assinatura; autorização negada antes de qualquer consulta; objeto ausente; chave de outro projeto; validade acima de cinco minutos; URL sem HTTPS; falha do provedor sem vazamento da mensagem original.

## Limites

As dependências permanecem injetadas e simuladas. Não existe adaptador Supabase conectado, consulta real de metadados, URL assinada real, download de objeto, execução PostgreSQL/RLS ou prova de persistência. A função não cria serviço, conta, bucket, segredo ou custo. A integração deve derivar `requestedBy` da sessão validada no backend e não do corpo do cliente.

A execução local de testes não foi realizada via API nesta sessão; aguardar CI integral na HEAD exata do PR. VTX-154 permanece parcial. Produtor não mescla; sem auto-merge.
