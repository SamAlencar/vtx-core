# Runbook — rotação e revogação do token dedicado do canal de decisões

**Escopo:** token GitHub dedicado usado pela função server-side da VTX-305 para abrir PRs de registros estruturados. O token do Cloudflare Access usado para autenticar o usuário é uma credencial distinta; não rotacionar ambos no mesmo procedimento sem plano específico.

**Estado atual:** procedimento preparado, não executado. VTX-305 e VTX-306 continuam aguardando. Este documento não autoriza criar credencial, alterar segredo, publicar, implantar ou revogar acesso.

## Pré-condições obrigatórias

1. Samuel concluiu VTX-305 e VTX-306, confirmou o desenho e autorizou a janela operacional.
2. Identificar no código da função o nome exato do binding/secret configurado; não presumir nome de variável ou criar binding paralelo.
3. Confirmar proprietário, repositório único e escopos mínimos exigidos pelo código. O PAT fine-grained deve limitar-se ao repositório necessário e às permissões estritamente usadas para criar branch/commit/PR; não conceder administração, Actions, secrets ou acesso a outros repositórios.
4. Confirmar operador autorizado, canal de comunicação e plano de retorno. Segredo é inserido somente no painel seguro da Cloudflare, nunca em issue, PR, terminal compartilhado, chat, front-end ou arquivo versionado.

## Rotação planejada (credencial antiga não comprometida)

1. Registrar janela, responsável, escopo, validade e identificador não secreto da credencial antiga; não copiar o valor.
2. Criar novo token fine-grained com expiração curta compatível com a política aprovada e permissões Contents (read/write) e Pull requests (read/write), e somente no repositório confirmado no passo 3.
3. Atualizar o secret no ambiente Cloudflare correspondente, usando o nome exato descoberto no código VTX-305. Não alterar variáveis públicas nem expor o valor em logs.
4. Implantar somente após autorização de Samuel. Verificar configuração ativa sem imprimir valor, então executar o smoke test sintético do fluxo: Access válido, registro sintético, PR esperado e CI do validador.
5. Confirmar que o cartão VTX-306 exibe o estado esperado e que o PR contém somente o registro sintético. Verificar logs por ausência de token, e-mail não autorizado, payload ou cabeçalho sensível.
6. Só depois do teste positivo, revogar o token antigo no GitHub. Registrar horário, identidade não secreta e resultado da revogação.
7. Fazer teste negativo controlado com a credencial antiga fora de uso; confirmar falha sem fallback permissivo. Revalidar o token novo e o CI.
8. Registrar evidência sanitizada: janela, escopo, referência da alteração, smoke tests, confirmação de revogação e responsável. Nunca registrar valor, prefixo, hash reversível, cabeçalho ou captura de tela do segredo.

## Revogação emergencial (suspeita de exposição)

1. Samuel/operador autorizado revoga imediatamente o token suspeito no GitHub; não manter período de sobreposição.
2. Remover/substituir o secret correspondente no ambiente Cloudflare e suspender a função se não houver credencial segura. Não enfraquecer validação nem aceitar identidade enviada pelo navegador.
3. Investigar logs e PRs do período, sem copiar segredo ou dados pessoais para o repositório. Registrar apenas horários, IDs e resultado sanitizado.
4. Emitir nova credencial somente após autorização, escopo mínimo e revisão do código/configuração; aplicar os passos da rotação planejada, sem reativar a credencial comprometida.
5. Se a credencial do Cloudflare Access também estiver suspeita, tratar como incidente separado, invalidar/reemitir segundo o procedimento do Access e reverificar assinatura, audiência e e-mail autenticado no servidor.

## Critérios de sucesso / interrupção

- Sucesso: token novo funciona somente no repositório/ações previstos; token antigo revogado; smoke test positivo; teste negativo de revogação falha fechado; nenhum segredo em logs, front-end ou Git.
- Interromper e escalar a Samuel: permissão adicional necessária, escopo não identificável, função/cartão ainda não implantados, falha de autenticação, PR inesperado, log com dado sensível, custo, mudança administrativa ou necessidade de produção não autorizada.
- Não usar comentário, issue ou silêncio como aprovação. Um registro só vale após CI verde, revisão independente na HEAD exata e merge, conforme `knowledge/processos/canal-decisoes.md`.

## Verificações locais sem credencial

```bash
python -m unittest discover -s tests -p 'test_vtx308_ensaio_canal.py' -v
python scripts/validar_decisoes_canal.py --raiz .
```

O segundo comando valida o estado versionado do canal; não simula Cloudflare, Access, GitHub API, interface ou deploy.
