# VTX-281 — fechamento do mapa de contas e acessos externos

Data: 15/12/2026
Entregável: `knowledge/operacao/contas-e-acessos.md`
Base: main `0692930bc0c1edbc4583ded76f3cca27e58736db`

## Aceite

Mapa documental de contas e acessos externos: conta, dono, finalidade e local onde o acesso vive, sem segredo; painel e Drive identificados; pilotos separados de clientes. A reconciliação anterior (PR #468) deixou o mapa parcial porque `plataforma-projetos`/`vtx-acompanhamento` constavam "a confirmar", faltavam contas em uso (ChatGPT, editores, site do med-hub) e nenhum repositório tinha sido verificado na plataforma.

## Verificação realizada

Leitura somente-leitura pela API do GitHub com o token fine-grained já autorizado do Samuel (operação `verify` do helper da coordenação), em 15/12/2026. Nenhum secret, sessão, billing ou conteúdo de cliente foi lido; nenhuma escrita externa além deste PR.

| Repositório | Status | Visibilidade | Branch padrão | Alcance do token |
|---|---|---|---|---|
| `SamAlencar/vtx-core` | 200 | público (temporário, para o CI) | `main` | escrita e administração |
| `SamAlencar/painel-central` | 200 | público | `main` | escrita e administração |
| `SamAlencar/vtx-acompanhamento` | 200 | público (temporário, para o CI) | `main` | escrita e administração |
| `SamAlencar/plataforma-projetos` | 200 | público (temporário, para o CI) | `master` | escrita e administração |
| `SamAlencar/4medco-med-hub` | 200 | privado | `main` | escrita e administração |
| `SamAlencar/vtx-systems-site` | 200 | privado | `main` | escrita e administração |
| `SamAlencar/4medco-website` | 200 | privado | `main` | escrita e administração |

Correções que a verificação impôs ao mapa: `vtx-acompanhamento` (F11) e `plataforma-projetos` (F13) são repositórios distintos e existentes, não "nome provisório a confirmar"; `4medco-website` entrou como projeto interno privado; visibilidade e branch padrão de cada repositório ficaram registrados.

## Contas reconciliadas sem consulta externa

- **Google/Drive:** conta, pasta `VTX - Empresa de Agentes IA` e conectores OAuth sem senha, conforme documentação do núcleo; permissões por pasta/arquivo/conector não auditadas.
- **ChatGPT e editores (Cursor/VS Code):** contas do Samuel em uso operacional documentado (frentes de agentes; piloto VTX-279); plano e permissões não auditados.
- **Supabase Free e Cloudflare Pages:** projetos criados pelo Samuel segundo registro da coordenação em 15/12/2026; nomes ainda não informados (pendência dele, sem chaves no chat), permissões não verificadas. As evidências da VTX-154 registram a mesma pendência de nomes.
- **Bitwarden:** padrão decidido em 12/12/2026 (`.env` local fora do Git, GitHub Secrets/Environments, Bitwarden; 1Password descartado por custo); existência/plano/permissões da conta não auditados.
- **Contas de serviço:** nenhuma provisionada; VTX-292 (PR #464) é o padrão normativo e aguarda A2 de ferramenta concreta; o executor da VTX-289 é referência sintética, sem conta externa.
- **Clientes:** inventário vazio válido em 15/12/2026 fora dos pilotos (VTX-255 / PR #467); inventário futuro em local privado.

## Manutenção

O mapa ganhou seção de manutenção: dono (Samuel), atualização no mesmo PR da mudança de acesso, estado da evidência por linha, entrada de conta fora do fluxo controlado só por informação do Samuel e gatilhos de revisão completa (primeiro cliente, primeira conta de serviço, retorno a privado, auditoria de acessos). Sem isso o mapa voltaria a ficar parcial a cada conta nova.

## Verificação automatizada

`tests/test_vtx281_contas_acessos.py` cobre campos mínimos, contas relevantes, inventário de clientes com fonte, contas de serviço não inferidas, limites/A2, os sete repositórios verificados com visibilidade e branch padrão, ChatGPT/editores, manutenção do mapa e ausência de formatos comuns de segredo.

## Limites fora do aceite

- Permissões efetivas, sessões e billing de Google, ChatGPT, editores, Supabase, Cloudflare e Bitwarden não foram auditados; o aceite é o mapa com estado da evidência por linha, não auditoria de plataforma.
- Nomes dos projetos Supabase/Cloudflare dependem do Samuel; ao informar, as linhas são atualizadas pela manutenção do mapa, sem reabrir a tarefa.
- Conta fora do fluxo controlado só entra por informação do Samuel; nenhuma varredura de contas pessoais foi feita.
- Nenhum segredo real, conta nova, custo, dado pessoal ou A2 neste fechamento. Produtor não mescla.
