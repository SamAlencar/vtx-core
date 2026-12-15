# Evidência VTX-154 — armazenamento de arquivos grandes

Data: 2026-12-14

## Escopo executado neste incremento

- Comparação documental de Supabase Storage Free e Cloudflare R2 Standard com base nas páginas oficiais consultadas em 14/12/2026.
- Regras para upload retomável (TUS/multipart), integridade SHA-256, deduplicação isolada por tenant/projeto, acesso privado, criptografia, backup e limites de parada antes de custo.
- Teste contratual em tests/test_armazenamento_arquivos_grandes.py e entrada no índice de conhecimento.
- Reconciliação do backlog: VTX-154 registrada como em andamento, sem antecipar conclusão.

## Fontes e fatos conferidos

- Supabase Storage Free: 1 GB de armazenamento, limite de 50 MB por arquivo e 5 GB cacheados + 5 GB não cacheados de egress no Free.
- Supabase recomenda TUS para arquivos acima de 6 MB; a sessão resumable pode expirar em 24 horas.
- Cloudflare R2 Standard: franquias mensais de 10 GB-mês, 1 milhão de operações Classe A, 10 milhões Classe B e egress sem tarifa; multipart permite até 10.000 partes e objetos de até 5 TiB.
- R2 declara criptografia AES-256 em repouso e TLS em trânsito.
- As franquias e limites não equivalem a operação ativada nem garantem ausência de cobrança fora da franquia.

Fontes: https://supabase.com/docs/guides/storage/pricing · https://supabase.com/docs/guides/storage/uploads/file-limits · https://supabase.com/docs/guides/storage/serving/bandwidth · https://supabase.com/docs/guides/storage/uploads/resumable-uploads · https://developers.cloudflare.com/r2/pricing/ · https://developers.cloudflare.com/r2/objects/upload-objects/ · https://developers.cloudflare.com/r2/platform/limits/ · https://developers.cloudflare.com/r2/reference/data-security/

## Limitações explícitas

Não houve upload real, criação de conta/bucket, configuração de credencial, medição de tráfego, ensaio de deduplicação, backup externo ou restauração. Não houve execução local de testes, Ruff ou mypy: o sandbox está sem DNS conforme informado e esta rodada usa somente a API do GitHub. A validação executável fica delegada ao GitHub Actions no PR. O aceite integral permanece pendente do CI verde e da revisão na HEAD exata.
