# VTX-293 — registro de uso de acessos executado (fechamento)

Data: 15/12/2026 (noite, America/Sao_Paulo). Base: `main` `0a4e200b`.

## Aceite

> Registro de qual agente usou qual acesso, quando e para quê, sem registrar segredo.

## O que faltava e o que foi entregue

Os incrementos anteriores entregaram procedimento
(`knowledge/seguranca/auditoria-de-acessos.md`), JSON Schema do evento e
validador JSONL somente leitura, e a tarefa ficou parcial porque não
havia como **produzir** o registro: só validar um arquivo já sanitizado
vindo de fora. Este pacote entrega o registrador de referência
`scripts/registrar_uso_acesso.py`:

- `registrar`: acrescenta um evento por uso (agente/papel + referência
  opaca, apelido não secreto do acesso, recurso, ação, finalidade,
  tarefa, decisão, resultado), gerando `event_id` e `timestamp_utc`
  (UTC/RFC 3339) no ato. Eventos negados/falhos também são registrados.
- Append-only com cadeia de hashes SHA-256: cada linha liga
  `hash_anterior` ao `hash` da anterior (primeira: `GENESIS`);
  adulteração, remoção ou reordenação quebra a verificação, e registrar
  sobre cadeia quebrada é recusado. Arquivo criado com permissão 0600,
  `O_APPEND` + `fsync`.
- Fail-closed sem eco: referência fora do padrão slug opaco ou qualquer
  valor com cara de credencial (token GitHub/AWS/Stripe/Slack, chave
  privada, `Bearer`, `senha:`/`token:` etc.), e-mail, CPF ou URL é
  recusado com código genérico, sem gravar nada e sem exibir o valor.
- `verificar`: confere a cadeia inteira e devolve contagem + hash final.
- `consultar`: lista eventos por agente, acesso ou tarefa — a resposta
  direta a "qual agente usou qual acesso, quando e para quê". Os
  eventos conformam o schema existente e passam no validador oficial
  `scripts/validar_eventos_auditoria.py`.

## Demonstração executada (acesso sintético, execução real)

Comandos executados em 2026-12-15 23:07 America/Sao_Paulo
(2026-12-16T02:07:24Z) sobre `/tmp/vtx293-registro.jsonl`, com apelidos
sintéticos (`acesso-sintetico-demo`, `recurso-sintetico-demo`) — nenhum
acesso, conta ou log real:

1. `agente-produtor`/`agente-vtx-293`, leitura, permitido/sucesso,
   finalidade "demonstracao VTX-293: leitura sintetica registrada",
   tarefa VTX-293 → `evt-8f96d2a127614680946856d022f2df55`,
   hash `266d136e…`.
2. Mesmo agente, administração, **negado/falha**, finalidade
   "tentativa administrativa sintetica negada" →
   `evt-f06f08586e3c4007b7e5f472d0a52a60`, hash `bad0f978…`,
   `hash_anterior` = hash do evento 1.
3. `agente-revisor`/`agente-revisor-demo`, leitura, permitido/sucesso →
   `evt-1819cbff985944f8bfa7ee07a0273d74`, hash final
   `094df59cc933330f2368cef2c7fd5a1831a56af06c14f93cbba3b5a38276ad29`.
4. `verificar` → `{"eventos": 3, "hash_final": "094df59c…"}`.
5. `consultar --task-ref VTX-293` devolveu os 3 eventos; extraídos para
   JSONL e conferidos pelo validador oficial:
   `OK: 3 evento(s) validado(s).`
6. Tentativa de registrar finalidade contendo `senha: …` foi recusada
   (`{"erro": "valor_proibido:purpose"}`, saída 1) e nada foi gravado:
   `verificar` continuou com 3 eventos e o mesmo hash final.

## Testes

`tests/test_registrar_uso_acesso.py` (8 testes após a correção de revisão): resposta
quem/acesso/quando/para quê com filtros; evento negado registrado;
conformidade com schema + validador existentes; adulteração e remoção
quebram a cadeia; registrar recusa cadeia já quebrada; segredo/dado
pessoal recusados sem eco (8 casos); CLI registrar/verificar/consultar
e recusa sem gravar. Rodados junto de `tests.test_auditoria_acessos`:
16 testes OK localmente na entrega do produtor; o revisor rodou os 8 testes do registrador localmente (OK) após as correções abaixo.

## Limites nomeados (fora do aceite literal)

- O arquivo local é append-only por construção, **não é WORM** e não
  substitui o log nativo da plataforma de origem: quem tem escrita pode
  substituir o arquivo inteiro por uma cadeia nova. Ancoragem externa
  do hash final é o passo seguinte.
- Conectar cada fonte real de auditoria (log nativo de cada plataforma)
  e definir retenção/cobertura por conta exige A2 por fonte; nenhuma
  conta, sessão, permissão ou log real foi consultado ou alterado, e
  nenhum evento real foi inventado — a demonstração usa apelidos
  sintéticos, como nos fechamentos da VTX-289/VTX-290.
- Registrar não concede acesso: decisão/resultado são declarados por
  quem chama e reconciliados na rotina mensal do procedimento.

Sem segredo, dado pessoal, custo, deploy, publicação ou A2. Produtor
não mescla.

## Correções da revisão independente

- `lint-python` vermelho (RUF100): removidos os dois `noqa: E402` não
  usados no teste.
- `qualidade` vermelho (gitleaks, 1 achado): o valor sintético de teste
  após a palavra de credencial na finalidade disparava a regra
  `generic-api-key`. Não é segredo real; o teste passou a montar o valor
  em tempo de execução e o achado histórico do commit do produtor foi
  registrado por fingerprint exato em `.gitleaksignore` (o gitleaks
  varre o histórico inteiro), sem afrouxar nenhuma regra.
- Endurecimento do registrador: `event_id` fora do padrão `evt-...` é
  recusado (antes um chamador da API poderia embutir valor arbitrário
  nesse campo), `event_id` repetido é recusado, leitura da cadeia +
  acréscimo sob trava exclusiva do arquivo e permissão 0600 garantida
  mesmo em arquivo preexistente mais aberto, com teste novo cobrindo os
  três pontos.
