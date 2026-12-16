# Mapa de contas e acessos

Sem segredo aqui: só conta, dono, finalidade e onde o acesso vive. Este mapa registra as contas e acessos externos conhecidos da VTX, com o estado da evidência de cada linha; não substitui a conferência de permissões ativas na plataforma. Última reconciliação: 15/12/2026 (VTX-281), com verificação somente-leitura dos repositórios GitHub pela API autorizada.

## Contas e serviços

| Conta ou serviço | Dono | Finalidade | Acesso vive em | Estado da evidência |
|---|---|---|---|---|
| GitHub SamAlencar | Samuel | Repositórios e CI | Login do Samuel; agentes usam token fine-grained do Samuel pela API, guardado no cofre de credenciais da coordenação, nunca no repositório nem no chat | Verificado em 15/12/2026: o token alcança todos os repositórios listados abaixo, com permissão de escrita e administração; sessões e billing não foram auditados |
| painel-central | Samuel | Painel público de acompanhamento | Repositório `SamAlencar/painel-central` e GitHub Pages; o workflow de atualização lê os repositórios dos projetos com token fine-grained somente-leitura guardado como secret do próprio painel | Repositório público verificado pela API em 15/12/2026; valor e escopo efetivo do secret de leitura não foram auditados |
| Google (Gmail, Drive, Agenda e Meet) | Samuel | Comunicação, arquivos e reuniões da VTX e projetos | Conta Google; pasta `VTX - Empresa de Agentes IA`; agentes usam conectores OAuth autorizados, sem receber a senha | Conta e localização do Drive documentadas; permissões efetivas por pasta, arquivo e conector não foram auditadas |
| ChatGPT | Samuel | Frentes produtoras e revisoras dos agentes (projetos por frente) | Login do Samuel; conversas por projeto/frente, sem credencial no repositório | Uso operacional documentado; plano, sessões e permissões da conta não foram auditados |
| Cursor e VS Code | Samuel | Editores do piloto de onboarding (VTX-279) e do trabalho local | Login e máquina do Samuel | Uso documentado; contas, planos e extensões não foram auditados |
| Supabase dev | Samuel | Piloto med-hub e site (persistência gratuita da VTX-154) | Variáveis locais e GitHub Secrets, conforme ambiente; chaves nunca no chat | Projetos Supabase Free criados pelo Samuel segundo registro da coordenação em 15/12/2026; nome e `project_ref` ainda não informados, permissões não verificadas |
| Cloudflare Pages | Samuel | Preview/hospedagem do site e do med-hub | Login do Samuel | Projeto criado pelo Samuel segundo registro da coordenação em 15/12/2026; nome ainda não informado, permissões não verificadas |
| Bitwarden | Samuel | Cofre de segredos (padrão decidido em 12/12/2026; 1Password descartado por custo) | Conta do Samuel; `.env` local fora do Git e GitHub Secrets/Environments completam o padrão (VTX-289) | Política e executor de referência documentados; existência, plano e permissões efetivas da conta não foram auditados |
| Identidades técnicas / contas de serviço | Nenhuma provisionada ou confirmada | Acesso automatizado futuro por ferramenta, projeto e ambiente | Procedimento em `contas-de-servico.md`; nenhum segredo ou login registrado | VTX-292 (PR #464) define o padrão, mas não criou conta, sessão, credencial, integração ou permissão; o executor da VTX-289 usa identidade lógica sintética de referência, sem conta externa |

## Repositórios e projetos

Verificação somente-leitura pela API do GitHub em 15/12/2026 (existência, visibilidade e branch padrão; nenhum conteúdo de cliente, secret ou billing lido). Repositórios públicos temporariamente para o CI rodar voltam a privados por decisão do Samuel; cópias e forks do período público permanecem.

| Repositório/projeto | Classificação | Dono/conta | Finalidade e estado |
|---|---|---|---|
| `SamAlencar/vtx-core` | Núcleo VTX | Conta GitHub SamAlencar | Fonte da verdade do processo, backlog e conhecimento; público temporariamente (intenção registrada: privado); branch padrão `main`; não é repositório de cliente |
| `SamAlencar/painel-central` | Painel VTX | Conta GitHub SamAlencar | Painel público de acompanhamento; público; branch padrão `main` |
| `SamAlencar/vtx-acompanhamento` | Piloto interno (F11) | Conta GitHub SamAlencar | Acompanhamento de projetos; público temporariamente para o CI; branch padrão `main`; não é repositório de cliente |
| `SamAlencar/plataforma-projetos` | Piloto interno (F13) | Conta GitHub SamAlencar | Plataforma de projetos; público temporariamente para o CI; branch padrão `master`; não é repositório de cliente |
| `SamAlencar/4medco-med-hub` | Piloto interno | Conta GitHub SamAlencar | Produto piloto med-hub; privado; branch padrão `main`; não classificar como cliente pagante |
| `SamAlencar/vtx-systems-site` | Projeto interno VTX | Conta GitHub SamAlencar | Site institucional da VTX; privado; branch padrão `main`; não é repositório de cliente |
| `SamAlencar/4medco-website` | Projeto interno VTX | Conta GitHub SamAlencar | Site do med-hub; privado; branch padrão `main`; não é repositório de cliente |
| `sandbox-impeccable`, `sandbox-trail-code` | Sandboxes internos | VTX | Pilotos de ferramentas dentro do vtx-core; explicitamente não são repositórios de clientes |
| Repositórios de clientes | Nenhum cliente gerado registrado em 15/12/2026 | Inventário operacional deve ficar em local privado, fora do vtx-core | A VTX-255 (PR #467) confirmou que o inventário vazio é válido no estado atual fora dos pilotos: a fase de primeiros clientes ainda não gerou repositório de cliente e nenhum inventário operacional foi localizado no core. Ao gerar o primeiro cliente, registrar nome e caminho somente no inventário privado |

## Estado do inventário de clientes — 15/12/2026

A verificação da VTX-255 (PR #467) confirmou que, fora dos projetos-piloto, nenhum repositório de cliente foi gerado/registrado até esta data. O inventário operacional vazio é válido para o estado atual. O arquivo que futuramente nomeará repositórios de clientes deve permanecer fora deste repositório; ao gerar o primeiro cliente, registrar nele apenas nome e caminho e executar `python scripts/sincronizar_regras.py --verificar-inventario <inventario-privado.json>`. Evidência: [VTX-255 — inventário de clientes](../../docs/evidencias/vtx-255-inventario-clientes-2026-12-15.md).

Os pilotos `4medco-med-hub`, `vtx-acompanhamento` e `plataforma-projetos` continuam classificados como internos, não como clientes pagantes. O inventário vazio não afirma inexistência de repositórios externos que não tenham sido gerados pelo fluxo controlado da VTX.

## Manutenção do mapa

- Dono do mapa: Samuel; a coordenação (Devi) atualiza a linha no mesmo PR em que uma conta, repositório ou acesso é criado, alterado, revogado ou descoberto, sempre sem segredo.
- Cada linha declara conta, dono, finalidade, onde o acesso vive e o estado da evidência (verificado pela API, documentado ou não auditado). Linha sem evidência não vira afirmação: registra-se o que falta e quem pode confirmar.
- Conta ou repositório fora do fluxo controlado só entra no mapa quando o Samuel informar; a ausência de linha não é prova de inexistência, e nenhuma varredura de contas pessoais é feita sem autorização dele.
- Revisão completa do mapa: ao gerar o primeiro cliente, ao provisionar a primeira conta de serviço (VTX-292), ao voltar repositórios a privados e no ciclo de auditoria de acessos.
- Encerramento de acesso segue o checklist de encerramento do projeto e a rotação/revogação de segredos; revogar antes de atualizar o mapa deixa linha órfã, atualizar sem revogar deixa acesso vivo sem registro.

## Limites e validação pendente

- Este documento é um inventário de contas e acessos, não uma leitura de sessões, billing ou secrets das contas. Permissões efetivas do Google, do ChatGPT, dos editores, do Supabase, da Cloudflare e do Bitwarden continuam não verificadas; no GitHub, a verificação cobriu existência, visibilidade, branch padrão e alcance do token da coordenação.
- Não registrar e-mail de login, senha, token, chave, URL privada com credencial, dado pessoal de cliente ou conteúdo de `.env`.
- Para cada novo cliente, registrar apenas identificador do projeto, repositório, dono da conta, finalidade, responsável operacional e referência segura de onde o acesso é gerido, no inventário privado. Não copiar a credencial.
- Nomes dos projetos Supabase Free e Cloudflare Pages seguem pendentes de informação do Samuel (sem chaves no chat); ao serem informados, atualizar as linhas e o estado da evidência.
- Conta nova, credencial nova, permissão nova, compartilhamento externo ou escrita em serviço externo é A2 individual do Samuel. Este mapa não concede autorização.

## Referências

- [Google Workspace: Gmail, Drive, Agenda e Meet](../ferramentas/comunicacao/google-workspace.md).
- [Projeto interno: plataforma de acompanhamento](../projetos-internos/plataforma-acompanhamento.md).
- [Projetos e isolamento por cliente](../../projects/README.md).
- [Cofre de segredos para agentes](../seguranca/cofre-de-segredos.md).
- [Contas de serviço](contas-de-servico.md) — padrão normativo, sem identidade técnica provisionada (VTX-292 / PR #464).
- [Evidência do inventário de clientes](../../docs/evidencias/vtx-255-inventario-clientes-2026-12-15.md).
- [Evidência de fechamento da VTX-281](../../docs/evidencias/vtx-281-fechamento-2026-12-15.md).
- [Governança e aprovações](../processos/governanca-e-aprovacoes.md).
