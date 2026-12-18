# VTX-302 — follow-up de variantes e bloqueios B-09 (2026-12-18)

## Estado e base

- Rodada: 2026-12-18 03:49 America/Sao_Paulo.
- Repositório: `SamAlencar/vtx-core`.
- Base conferida pela API: `main` em `c73e69ee980ff939655751236f98eaf789fcec2f`.
- PR #760 já mesclado; este follow-up não altera nem reabre aquele PR.
- Método: leitura pelo conector GitHub. Tentativa de clone falhou por DNS (`Could not resolve host: github.com`).
- Nenhuma alteração de código ou teste foi enviada nesta parcial; ruff e testes locais não foram executados. Não se declara CI nem validação local.

## Sondagem sintética planejada — sem sobrebloquear prosa

A inspeção do auditor atual e dos contratos existentes aponta que a próxima bateria deve separar explicitamente:

1. **Positivos:** atribuições inequívocas a campos de credencial (`api_key`, `clientSecret`, `access_token`, `password`) com valores sintéticos não mascarados, em JSON/YAML/XML e em variantes de separador.
2. **Negativos de prosa:** frases documentais como “o cabeçalho Authorization descreve o mecanismo de autenticação”, “a senha é redefinida pelo usuário” e descrições de campos/metadados que mencionam `token`, `secret` ou `password` sem conter valor.
3. **Negativos de placeholders:** referências a variáveis, marcadores documentados e valores vazios, sem aceitar placeholder embutido como máscara de um valor maior.
4. **Privacidade da saída:** qualquer positivo deve gerar somente contagem/tipo/localização; nenhum valor sintético pode aparecer no relatório.
5. **Formato/ambiguidade:** aspas, camelCase, XML, separadores e texto adjacente devem ter expectativas explícitas por caso; prosa natural sem atribuição não pode virar achado apenas por conter vocabulário de segurança.

Esses casos são plano de cobertura, não testes executados nem resultados afirmados. A implementação deve preservar os positivos existentes e só alterar a classificação após testes negativos/positivos passarem localmente.

## Parcial nomeada — B-09 / dono: Samuel

Permanecem quatro decisões/limites sob responsabilidade de Samuel:

- **B-09:** decidir individualmente a proteção das oito branches padrão atualmente sem proteção.
- **Intenção dos repositórios:** confirmar individualmente `acestep-runpod`, `percept-drive`, `pub-policy` e `tek-token`.
- **Credencial de leitura:** autorizar ou não credencial de leitura para consultar alertas de segurança do workflow; HTTP 403 continua sendo lacuna, nunca zero alertas.
- **Escopo de logs/artefatos:** decidir entre escopo minimizado de leitura ou ajuste formal do critério antes de qualquer inspeção integral. A amostra de um artefato e um log por repositório não prova ausência absoluta; conteúdo real/pessoal permanece fora desta rodada.

Nenhuma decisão A2 foi tomada. Nenhuma credencial foi criada/usada, permissão ou visibilidade alterada, publicação realizada, segredo exibido, nem dado real/pessoal acessado.

## Reconciliação e reuso

- Mestre e diário de 2026-12-18 preservam VTX-302 como `em andamento`; ROADMAP não foi editado manualmente (status/título/entregável não mudaram).
- Reuso consultado: `scripts/auditar_superficies_publicas.py`, `tests/test_auditar_superficies_publicas.py`, `tests/test_vtx302_auditor_superficies.py`, relatório de classificação, evidência watchdog #760, esquema/README da frequência e gerador oficial do ROADMAP apenas como referência.
- Nenhum script, skill ou template novo foi criado/reutilizado; nenhuma regra de Gitleaks ou ignore foi alterada. Não há achado que justifique enfraquecer Gitleaks ou adicionar ignore.
- Declaração de reuso: os artefatos listados acima foram consultados para localizar a cobertura já existente e delimitar os próximos casos; não foram copiados nem executados nesta rodada.
- Frequência de acesso registrada em `registro/frequencia-acesso/2026-12.jsonl`.

Produtor não revisa nem mescla o próprio PR.
