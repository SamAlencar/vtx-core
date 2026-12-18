# VTX-302 — follow-up esquema/referência/metadado (2026-12-18)

## Estado e base

- Produtor, rodada watchdog das 08:05 America/Sao_Paulo, sobre a
  `main` em `552aa35ef89b7462810114c21637de0fc1dec657` (pacote
  anterior PR #766 mesclado; nenhum PR VTX-302 aberto reconfirmado
  antes de escrever, sem duplicar). VTX-302 segue `em andamento`,
  parcial nomeada; produtor não revisa nem mescla o próprio PR.
- Só valores sintéticos fictícios; nenhum valor aparece em relatório
  (o auditor só conta). Nenhuma regra de Gitleaks enfraquecida,
  nenhum ignore adicionado.

## Sondagem sintética e fechamento no mesmo auditor

Variantes do mesmo mecanismo que escapavam da `main` e foram
fechadas em `scripts/auditar_superficies_publicas.py`, fail-closed:

1. Esquema `Authorization` genérico (`X-Token`, `Signed`, `Secret`
   e qualquer esquema futuro) com valor que parece credencial;
   parâmetro `hash=` de `MAC`/`Hawk` e `response=` de `Digest` após
   outros parâmetros. Esquema descrito em prosa segue sem achado.
2. Chaves do mesmo mecanismo: frase/seed/material
   (`seed_phrase`, `recovery_phrase`, `pass_phrase`, `mnemonic`,
   `private_seed`, `key_material`), qualificador de cofre/KMS/raiz/
   backup (`vault_key`, `kms_key`, `root_key`, `backup_key`,
   `recovery_key`), código de ativação/licença/convite/um uso/dois
   fatores (`activation_code`, `one_time_code`, `2fa_code`) e
   assinatura/assertion (`X-Signature`, `hmac_signature`,
   `client_assertion`). Seed/frase/material sozinhos e
   `cache_key`/`sort_key` seguem genéricos.
3. Separador símbolo fraco (aspas angulares, setas, estrela,
   geométrico, matemático) exigindo valor que parece credencial;
   concatenação `'-'.join([...])` e continuação de linha com barra
   invertida entre literais.
4. Fallback/padrão literal após referência genérica
   (`Deno.env.get(...) ?? "valor"`, `import.meta.env.CHAVE ||
   "valor"`, `settings.get(...) or "valor"`,
   `getSecret("api_key", "valor")`, `config.get("api_key",
   "valor")`), classificando pelo nome referenciado e sem duplicar
   a cadeia de ambiente já coberta.
5. Metadado mascarando valor longo letra+dígito sem separador
   (`token_version`, `secret_file`, `api_key_hint`,
   `password_hash`, `secret_data`, `key_data` com valor opaco).

Sobrebloqueios corrigidos sem afrouxar: referência sem literal por
chamada/índice/atributo (`Deno.env.get("API_KEY")`,
`Bun.env.API_KEY`, `import.meta.env.API_KEY`,
`ENV.fetch("API_KEY")`, `System.getenv("API_KEY")`,
`config.get("api_key")`, `settings.API_KEY`,
`vault.get("api_key")`, `getSecret("api_key")`,
`environ["API_KEY"]`) não é o valor; o argumento precisa parecer
nome de chave, então literal opaco em chamada não mascara. Caminho
de arquivo com dígito, `access_key_id`/`token_id`,
`token_fingerprint`, versão curta, hash curto e prosa com símbolo
seguem sem achado.

Regressão sintética nova em
`tests/test_vtx302_auditor_superficies.py`
(`test_variantes_esquema_referencia_metadado_produtor`):
44 positivos e 27 negativos, cada positivo contando exatamente um.
Suíte do arquivo local em árvore simulada: 38/38 verde;
`py_compile` ok. Ruff indisponível localmente (declarado); lint e
suíte completa ficam no CI integral da HEAD final. Sondagem ampla
do produtor: 173 candidatos positivos e 42 negativos, restando só
`access_key_id` e `token_fingerprint` sem contagem, por serem
identificador público, não credencial.

## Parcial nomeada — dono: Samuel

Inalteradas as quatro pendências do pacote anterior:

- **B-09:** proteção das oito branches padrão sem proteção.
- **Intenção dos repositórios:** `acestep-runpod`, `percept-drive`,
  `pub-policy` e `tek-token`, individualmente.
- **Credencial de leitura** para alertas de segurança do workflow;
  HTTP 403 continua lacuna, nunca zero alertas.
- **Escopo de logs/artefatos:** decisão de escopo minimizado ou
  ajuste formal do critério antes de inspeção integral.

Nenhuma decisão A2 executada, custo, publicação, segredo real, dado
real/pessoal ou mudança administrativa.

## Reconciliação e reuso

- Mestre e diário de 2026-12-18 preservam VTX-302 como
  `em andamento`, uma entrada cada; ROADMAP fora do diff (status,
  título e entregável não mudaram), paridade no gate `qualidade`.
- Declaração de reuso: reaproveitados e úteis o mesmo auditor
  `scripts/auditar_superficies_publicas.py` e o mesmo arquivo de
  testes (sem script novo), evidência anterior do PR #766,
  mestre/diário, `knowledge/INDEX.md` e esquema da frequência;
  ROADMAP só consultado. Nenhuma skill ou template novo foi criado;
  lacuna procurada e não achada além das variantes fechadas — as
  formas couberam no mecanismo existente, generalizando esquema,
  separador, referência e metadado em vez de enumerar caso a caso.
- Frequência do produtor registrada em
  `registro/frequencia-acesso/2026-12.jsonl`, em união com a
  `main` (sincronizar em união se outro PR mesclar antes).
