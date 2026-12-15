# Evidência VTX-154 — planejador sintético de reconciliação

Data: 2026-12-15
Base sincronizada: `bb68e06c5ca21824c61e4f051e3790009ad964ec`.

## Escopo

- Adicionado `scripts/vtx154_reconciliacao.py`, função pura que compara snapshots de inventário físico e metadados lógicos.
- Classifica objeto físico sem metadado, metadado sem objeto físico, divergência de tamanho e divergência de SHA-256.
- Resultado determinístico e somente-leitura; não sugere exclusão, reparo, upload, download ou mutação de banco.
- Entradas representam somente identificadores opacos, tamanho e hash sintético; nenhum conteúdo, nome de arquivo real, URL ou dado pessoal.

## Correção da revisão

- Valida explicitamente `chave` como texto não vazio antes de consultar duplicidade/hash.
- Valida explicitamente `sha256` como texto antes de verificar formato e comprimento.
- Testes sintéticos para chave inteira, lista não hashable, chave vazia/nula e hash nulo/não textual.
- Preserva a validação de tamanho e o caráter somente-leitura.

## Testes e verificação

Arquivo: `tests/test_vtx154_reconciliacao.py`.
Cobertura inclui snapshots iguais, quatro classes de divergência, ordenação determinística, duplicidade, tipos inválidos de chave/hash e tamanhos inválidos.

Execução local não realizada nesta sessão via API. Exigir CI integral verde na HEAD exata e revisão independente; nenhum resultado de teste é antecipado nesta evidência.

## Limites e segurança

O planejador não consulta Supabase/Storage, não aplica migração, não usa credenciais, não baixa objetos e não corrige divergências. Snapshots precisam ser obtidos por adaptador futuro autorizado e consistente; retenção, exclusão de órfãos, reconciliação transacional e tratamento de concorrência permanecem fora deste incremento. Um achado é apenas sinal para revisão, nunca autorização para apagar dados.

Nenhuma chave, serviço externo, conta, bucket, plano, recurso pago, dado pessoal, upload ou publicação foi usado. VTX-154 permanece parcial/em andamento.

**Produtor não mescla.**
