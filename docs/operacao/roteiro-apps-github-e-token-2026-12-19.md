# Roteiro agrupado: dois GitHub Apps e token da VTX-305

> Passo manual de Samuel, dono da conta. Decisão A2-2026-013
> (2026-12-19 06:41, America/Sao_Paulo): dois GitHub Apps por papel,
> um produtor e um revisor (VTX-292/VTX-227). Agrupado com o token
> dedicado da VTX-305 para ser uma sessão só. Nenhuma chave, token ou
> senha vai para o chat, para o repositório ou para o front.

## Antes de começar

- Faça na sua conta GitHub, com o segundo fator ativo.
- Tenha aberto o cofre aprovado (Bitwarden) para guardar as chaves
  privadas dos apps. Elas não aparecem de novo depois de geradas.
- Tempo estimado: uma sessão curta. Se algo na tela divergir deste
  roteiro, pare e conte para a Devi em vez de improvisar permissão.

## 1. App produtor

Em Settings, Developer settings, GitHub Apps, New GitHub App:

- Nome: `vtx-produtor` (se estiver ocupado, `vtx-produtor-agentes`).
- Homepage: a URL do repositório `vtx-core`.
- Webhook: desativado (desmarcar Active). Não precisamos receber
  eventos nesta etapa.
- Permissões de repositório, somente estas:
  - Contents: Read and write (branches e arquivos dos PRs).
  - Pull requests: Read and write (abrir e atualizar PR).
  - Issues: Read and write (comentários).
  - Checks: Read-only. Commit statuses: Read-only.
  - Metadata: Read-only (obrigatória).
  - Nada de Administration, Actions write, Secrets, Workflows,
    Members ou Organization.
- Onde pode ser instalado: Only on this account.
- Criar, gerar a chave privada (Generate a private key), guardar o
  arquivo no cofre como `vtx-produtor chave privada`. Não enviar
  para ninguém pelo chat.
- Instalar o app (Install App) somente nos repositórios da
  operação: `vtx-core`, `vtx-acompanhamento`, `plataforma-projetos`
  e `4medco-med-hub`. Nunca em All repositories.

## 2. App revisor

Repetir o mesmo caminho:

- Nome: `vtx-revisor` (se ocupado, `vtx-revisor-agentes`).
- Webhook desativado, instalação somente nesta conta, mesmos
  repositórios.
- Permissões de repositório, somente estas:
  - Contents: Read and write (o revisor corrige o PR em revisão).
  - Pull requests: Read and write (veredito formal e merge).
  - Issues: Read and write (comentários de revisão).
  - Checks: Read-only. Commit statuses: Read-only.
  - Metadata: Read-only.
  - Nada além disso. Em especial, sem Administration: ativar trava
    administrativa é decisão separada (VTX-250), não deste roteiro.
- Gerar a chave privada e guardar no cofre como
  `vtx-revisor chave privada`, separada da do produtor.

A separação é o ponto: PR aberto pelo app produtor só recebe
aprovação formal do app revisor, e o GitHub passa a recusar
autoaprovação. Um app único não daria isso.

## 3. Token da VTX-305, na mesma sessão

- Criar token fine-grained dedicado, só para o canal de decisões da
  plataforma de acompanhamento: acesso somente ao repositório
  `vtx-core`, permissão mínima para abrir PR (Contents e Pull
  requests, read and write), validade curta com renovação registrada.
- Guardar o valor diretamente como segredo na Cloudflare, no projeto
  da interface interna, conforme o runbook da VTX-305. O valor não
  passa pelo chat nem pelo front.
- Se a tela da Cloudflare pedir algo diferente do runbook, pare e
  conte para a Devi.

## 4. Depois de fazer, conte para a Devi

Só os nomes públicos dos apps e a confirmação de que as chaves estão
no cofre e o token está na Cloudflare. Nenhum valor. A operação
então provisiona o uso pelos agentes, testa produtor abrindo PR e
revisor aprovando formalmente, com evidência sanitizada, e só aí
VTX-292/VTX-227 avançam para fechamento. Revogar qualquer app ou
token é um clique nas configurações, e a rotação segue o documento
de rotação de segredos.
