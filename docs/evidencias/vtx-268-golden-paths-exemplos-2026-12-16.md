# Evidência — VTX-268 golden paths anotados (2026-12-16)

Base: `main` `7f97c95e202957de8b0652f2af2857b8ded9ef50` (69 tarefas
pendentes no ROADMAP gerado; 68 com este pacote), ressincronizada
pelo revisor independente só pela API do helper; revisor não mescla
nesta rodada — merge sequencial da coordenação.

## Aceite do mestre

Decompor em entregas independentes por padrão — (1) endpoint
autorizado e RLS; (2) formulário acessível; (3) webhook idempotente
e job com retry; (4) migração e rollback; (5) validação IFC — cada
exemplo com entrada, arquivos, código mínimo, testes, comandos,
erros comuns e anti-padrões; exemplos rodam no CI ou têm teste de
contrato; agente com pouco contexto adapta um deles sem ler a base
inteira.

## Entrega

- `knowledge/exemplos/README.md`: índice dos cinco padrões e
  protocolo de adaptação com pouco contexto (ler só o padrão).
- `knowledge/exemplos/01-endpoint-autorizado-rls.md`: RLS
  fail-closed (`enable` + `force` + política `auth.uid()` com
  `with check`) e handler que deriva o dono da sessão.
- `knowledge/exemplos/02-formulario-acessivel.md`: label/ajuda/erro
  ligados por `for`/`aria-describedby`, `autocomplete`, validação no
  servidor com mensagem por campo.
- `knowledge/exemplos/03-webhook-idempotente-job-retry.md`:
  assinatura HMAC sobre bytes crus com `compare_digest`,
  deduplicação por id do evento, retry com backoff/jitter/teto e
  morto registrado.
- `knowledge/exemplos/04-migracao-e-rollback.md`: expandir → migrar
  → contrair, leitura tolerante na transição, rollback ensaiado.
- `knowledge/exemplos/05-validacao-ifc.md`: camadas sintaxe STEP,
  `FILE_SCHEMA`, GlobalId (formato/unicidade) e IDS, fail-closed.
- `tests/test_golden_paths_exemplos.py`: contrato das seções e
  invariantes, blocos Python executados com dado sintético e
  exercício de adaptação de cada padrão (endpoint recusa sem sessão
  e filtra pelo dono; formulário valida por campo; webhook confere
  assinatura e teto de retry; migração lê formato antigo e novo;
  IFC recusa esquema/GlobalId inválidos).
- INDEX (linha 111) e `roteamento.json` (`fora_roteamento`)
  registram os seis documentos; registro no catálogo documental
  fica na fila de curadoria da VTX-300 (sem registro: 9 no total —
  os 6 novos mais os da VTX-063, VTX-156 e VTX-062).

## Limites nomeados

Exemplos sintéticos de referência: autenticação, provedor, fila,
banco e ferramenta IFC reais são do projeto adotante, que substitui
os dublês mantendo os invariantes. O exercício de adaptação é
sintético e executável no CI; uso por agente em projeto real de
cliente segue sendo evidência futura, não pré-condição do aceite
("rodam no CI ou têm teste de contrato"). Dependência VTX-183
(exemplo ponta a ponta de agente) concluída na main;
os padrões não dependem dos arquivos dela. Sem A2 novo, custo,
conta, segredo, dado pessoal ou publicação. ROADMAP regenerado só
pelo gerador oficial `scripts/gerar_roadmap.py` no mesmo diff.
