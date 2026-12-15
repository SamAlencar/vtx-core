# Evidência VTX-154 — planejador sintético de reconciliação

Data: 2026-12-15

## Escopo

- Adicionado `scripts/vtx154_reconciliacao.py`, função pura que compara snapshots de inventário físico e metadados lógicos.
- Classifica objeto físico sem metadado, metadado sem objeto físico, divergência de tamanho e divergência de SHA-256.
- Resultado determinístico e somente-leitura; não sugere exclusão, reparo, upload, download ou mutação de banco.
- Entradas representam somente identificadores opacos, tamanho e hash sintético; nenhum conteúdo, nome de arquivo real, URL ou dado pessoal.

## Testes

Arquivo: `tests/test_vtx154_reconciliacao.py`.

Cobertura sintética prevista: inventários iguais, quatro classes de divergência, ordenação determinística, chaves duplicadas, tamanhos inválidos (incluindo booleano) e hash malformado.

Verificação local não declarada: esta alteração foi preparada pela API do GitHub, sem checkout/runner local nesta sessão. O CI do PR deverá executar a suíte Python integral; nenhum resultado de teste é antecipado nesta evidência.

## Limites e segurança

O planejador não consulta Supabase/Storage, não aplica migração, não usa credenciais, não baixa objetos e não corrige divergências. Snapshots precisam ser obtidos por adaptador futuro autorizado e consistente; retenção, exclusão de órfãos, reconciliação transacional e tratamento de concorrência permanecem fora deste incremento. Um achado é apenas sinal para revisão, nunca autorização para apagar dados.

Nenhuma chave, serviço externo, conta, bucket, plano, recurso pago, dado pessoal, upload ou publicação foi usado. VTX-154 permanece parcial/em andamento.
