# VTX-260 — testes operacionais possíveis via GitHub Actions

- Data do registro: 2026-12-14 (horários do GitHub em UTC: 2026-12-15).
- Repositório: `SamAlencar/vtx-core`.
- Base examinada: `main` em `3bf48263657c585dc1e833489b1dbcd439f5052c`.
- Natureza: pacote complementar de evidência operacional automatizada; não é auditoria integral, pentest, certificação, ensaio de produção ou validação de runtime/editor real.

## 1. Execução verificável na base anterior à sincronização

- Workflow: `testes`, evento `push`, run #1877 / ID `49443412807`.
- HEAD exata: `3bf48263657c585dc1e833489b1dbcd439f5052c`.
- Resultado: **18/18 jobs concluídos com success**, incluindo `unittest`, `lint-python`, `lint-markdown`, `qualidade` e `ci-required`.
- Job `unittest`: **642 testes em 43,327 s; OK (skipped=2)**. Evidência obtida pelo log do job `152198299424`.
- Job `qualidade`: concluídos com sucesso validação de backlog/INDEX, validadores de catálogo/conexões/índice/roteamento/memória, geração oficial do ROADMAP, verificação de links, Gitleaks no histórico completo e validação/execução do hook Gitleaks via pre-commit. Log do job `152198299718`.
- ROADMAP gerado no job: `ROADMAP com 109 tarefas pendentes`; `git diff --exit-code -- knowledge/ROADMAP.md` passou.

## 2. Testes operacionais executados no runner

| Item | Estado | Evidência e limite |
|---|---|---|
| Hook preToolUse — envelope JSON | Feito | `tests/test_vscode_hooks_mcp.py::TestHookFormatoOficial.test_toolArgs_string_json` executou via subprocesso o script real; cobre deny de `.env`, allow de `.env.example`, deny de push para main e comandos perigosos, allow de comandos normais. |
| Hook preToolUse — entrada inválida | Feito | `test_entrada_stdin_ilegivel_falha_fechado` cobre JSON inválido, null e lista; resultado deny. |
| Hook preToolUse — matriz deny/allow | Feito | `test_hook_nega_segredo_e_git_perigoso`, `test_hook_permite_trabalho_normal_com_envelope_valido` e `test_payload_ausente_ou_estruturalmente_invalido_falha_fechado` passaram. |
| Hook pre-push — bloqueio da main | Feito em simulação isolada | `tests/test_pre_push_main.py::TestHookPrePush` cria bare remoto e clone temporários; testa push origin main, HEAD:main, HEAD:refs/heads/main, push sem argumentos com upstream main, exclusão da main e --all. As tentativas proibidas falham e a SHA da main remota temporária permanece inalterada. |
| Hook pre-push — caminhos permitidos | Feito em simulação isolada | Push de branch de PR, push subsequente via upstream, branch com nome semelhante e tag passam no remoto bare temporário. |
| Limite --no-verify | Demonstrado | `test_limite_no_verify_pula_o_hook` confirma que `--no-verify` contorna o hook local; limitação já documentada, não apresentada como proteção server-side. |
| Configuração de hooks e instalador | Feito por testes | Contrato do instalador idempotente, ausência de `core.hooksPath`, não sobrescrita de hook alheio e executabilidade do arquivo cobertos no mesmo conjunto. |
| Gitleaks / pre-commit | Feito no runner | O job qualidade validou configuração, instalou o ambiente do hook e registrou `Detect hardcoded secrets ... Passed`; Gitleaks histórico terminou sem achados bloqueantes. |

## 3. Limites e pendências nomeadas

- **Cursor/VS Code real:** pendente. Os testes exercitam o script por subprocesso e validam JSON/configuração; não demonstram instalação do hook no editor, chamada real de `preToolUse`, compatibilidade de runtime/editor ou interação humana.
- **Push remoto controlado:** pendente. O teste de pre-push usa repositório bare temporário local no runner; não foi feito push de teste para branch remota GitHub. Nenhum push para `main`.
- **Restauração real:** pendente. Não houve recuperação de backup em ambiente isolado nem medição real de RPO/RTO.
- **Integrações externas:** pendentes. Nenhum provedor, conta, endpoint, credencial ou ambiente de cliente foi exercitado.
- **Execução local nesta sessão:** não realizada; os resultados acima são do GitHub Actions. Não alegar comandos locais, clone, editor ou ambiente local.
- **Análise longitudinal:** parcial. Um run adicional verde confirma esta HEAD, mas não constitui amostra estatística suficiente para tendência mensal, taxa de falhas, fila, retries ou cancelamentos.
- **A-12:** permanece encaminhado à VTX-250; sem alteração de ruleset, permissões ou configuração administrativa.

## 4. Reconciliação e salvaguardas

- Backlog mestre e diário atualizados para apontar este relatório e a evidência do run #1877.
- VTX-260 permanece **em andamento/parcial**; este pacote não fecha a auditoria.
- `knowledge/ROADMAP.md` não foi editado manualmente: o job qualidade executou o gerador oficial e confirmou ausência de diff na base examinada. O CI deste PR deverá repetir a validação na HEAD final.
- Sem A2, custo, publicação, deploy, dados pessoais, credenciais, restauração, integração externa ou alteração administrativa.
- O produtor não mescla o próprio PR.
