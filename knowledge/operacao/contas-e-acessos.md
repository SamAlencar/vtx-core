# Mapa de contas e acessos

Sem segredo aqui: só conta, dono, finalidade e onde o acesso vive. Este mapa registra o que está documentado no vtx-core; não substitui a conferência de permissões ativas na plataforma.

## Contas e serviços

| Conta ou serviço | Dono | Finalidade | Acesso vive em | Estado da evidência |
|---|---|---|---|---|
| GitHub SamAlencar | Samuel | Repositórios e CI | Login do Samuel; acesso de agentes pelo conector autorizado | Conta e uso documentados; permissões por repositório devem ser conferidas na tarefa específica |
| painel-central | Samuel | Painel público de acompanhamento | Repositório `SamAlencar/painel-central` e GitHub Pages | Publicação pública documentada; administração no GitHub. Workflow, permissões e eventual secret de leitura não foram auditados |
| Google (Gmail, Drive, Agenda e Meet) | Samuel | Comunicação, arquivos e reuniões da VTX e projetos | Conta Google; pasta `VTX - Empresa de Agentes IA`; agentes usam conectores OAuth do Grok Bot, sem receber a senha | Conta gratuita e localização do Drive documentadas; permissões efetivas por pasta, arquivo e conector não foram auditadas |
| Supabase dev | Samuel | Piloto med-hub e site | Variáveis locais e GitHub Secrets, conforme ambiente | Referências documentadas; projeto e permissões atuais não foram verificados |
| Cloudflare Pages | Samuel | Preview/hospedagem do site | Login do Samuel | Serviço previsto/documentado; conta e projeto ativos não foram verificados |
| Bitwarden | Samuel | Cofre de segredos | Conta do Samuel | Política documentada; existência, plano e permissões efetivas da conta não foram auditados |
| Identidades técnicas / contas de serviço | Nenhuma provisionada ou confirmada | Acesso automatizado futuro por ferramenta, projeto e ambiente | Procedimento em `contas-de-servico.md`; nenhum segredo ou login registrado | VTX-292 (PR #464) define o padrão, mas não criou conta, sessão, credencial, integração ou permissão |

## Repositórios e projetos

| Repositório/projeto | Classificação | Dono/conta | Finalidade e estado |
|---|---|---|---|
| `SamAlencar/vtx-core` | Núcleo VTX | Conta GitHub SamAlencar | Fonte da verdade do processo, backlog e conhecimento; não é repositório de cliente |
| `SamAlencar/4medco-med-hub` | Piloto interno | Conta GitHub SamAlencar | Produto piloto med-hub; privado conforme README do projeto; não classificar como cliente pagante |
| `SamAlencar/vtx-systems-site` | Projeto interno VTX | Conta GitHub SamAlencar | Site institucional da VTX; repositório privado referenciado em `projects/README.md`; não é repositório de cliente |
| `plataforma-projetos` / `vtx-acompanhamento` | Projeto interno legado | Conta/repositório externo a confirmar | A documentação descreve a plataforma e cita `vtx-acompanhamento` como nome provisório; existência e permissões atuais não foram verificadas |
| `sandbox-impeccable`, `sandbox-trail-code` | Sandboxes internos | VTX | Pilotos de ferramentas; explicitamente não são repositórios de clientes |
| Repositórios de clientes | Nenhum cliente gerado registrado em 15/12/2026 | Inventário operacional deve ficar em local privado, fora do vtx-core | A VTX-255 (PR #467) confirmou que o inventário vazio é válido no estado atual fora dos pilotos: a fase de primeiros clientes ainda não gerou repositório de cliente e nenhum inventário operacional foi localizado no core. Ao gerar o primeiro cliente, registrar nome e caminho somente no inventário privado |

## Estado do inventário de clientes — 15/12/2026

A verificação da VTX-255 (PR #467) confirmou que, fora dos projetos-piloto, nenhum repositório de cliente foi gerado/registrado até esta data. O inventário operacional vazio é válido para o estado atual. O arquivo que futuramente nomeará repositórios de clientes deve permanecer fora deste repositório público; ao gerar o primeiro cliente, registrar nele apenas nome e caminho e executar `python scripts/sincronizar_regras.py --verificar-inventario <inventario-privado.json>`. Evidência: [VTX-255 — inventário de clientes](../../docs/evidencias/vtx-255-inventario-clientes-2026-12-15.md).

Os pilotos `4medco-med-hub` e `plataforma-projetos` continuam classificados como internos, não como clientes pagantes. O inventário vazio não afirma inexistência de repositórios externos que não tenham sido gerados pelo fluxo controlado da VTX.

## Limites e validação pendente

- Este documento é um inventário documental, não uma leitura de permissões, sessões, billing ou secrets das contas.
- Não registrar e-mail de login, senha, token, chave, URL privada com credencial, dado pessoal de cliente ou conteúdo de `.env`.
- Para cada novo cliente, registrar apenas identificador do projeto, repositório, dono da conta, finalidade, responsável operacional e referência segura de onde o acesso é gerido. Não copiar a credencial.
- O inventário de repositórios gerados está vazio conforme a evidência da VTX-255; a confirmação de repositórios externos fora do fluxo controlado depende de informação explícita do Samuel. Não presumir que projetos-piloto sejam clientes.
- Permissões efetivas, sessões, billing e secrets das contas Google, GitHub, Supabase, Cloudflare e Bitwarden continuam não verificados; nenhuma plataforma externa foi consultada nesta entrega.
- Conta nova, credencial nova, permissão nova, compartilhamento externo ou escrita em serviço externo é A2 individual do Samuel. Este mapa não concede autorização.

## Referências

- [Google Workspace: Gmail, Drive, Agenda e Meet](../ferramentas/comunicacao/google-workspace.md).
- [Projeto interno: plataforma de acompanhamento](../projetos-internos/plataforma-acompanhamento.md).
- [Projetos e isolamento por cliente](../../projects/README.md).
- [Cofre de segredos para agentes](../seguranca/cofre-de-segredos.md).
- [Contas de serviço](contas-de-servico.md) — padrão normativo, sem identidade técnica provisionada (VTX-292 / PR #464).
- [Evidência do inventário de clientes](../../docs/evidencias/vtx-255-inventario-clientes-2026-12-15.md).
- [Governança e aprovações](../processos/governanca-e-aprovacoes.md).
