# Mapa de contas e acessos

Sem segredo aqui: só conta, dono, finalidade e onde o acesso vive. Este mapa registra o que está documentado no vtx-core; não substitui a conferência de permissões ativas na plataforma.

## Contas e serviços

| Conta ou serviço | Dono | Finalidade | Acesso vive em | Estado da evidência |
|---|---|---|---|---|
| GitHub SamAlencar | Samuel | Repositórios e CI | Login do Samuel; acesso de agentes pelo conector autorizado | Conta e uso documentados; permissões por repositório devem ser conferidas na tarefa específica |
| painel-central | Samuel | Painel público de acompanhamento | GitHub Pages | URL pública documentada; workflow/secret de leitura não são inventariados aqui |
| Google (Gmail, Drive, Agenda e Meet) | Samuel | Comunicação, arquivos e reuniões da VTX e projetos | Conta Google; agentes usam conectores OAuth do Grok Bot, sem receber a senha | Conta gratuita e pasta "VTX - Empresa de Agentes IA" documentadas; permissões efetivas por pasta não foram auditadas |
| Supabase dev | Samuel | Piloto med-hub e site | Variáveis locais e GitHub Secrets, conforme ambiente | Referências documentadas; projeto e permissões atuais não foram verificados |
| Cloudflare Pages | Samuel | Preview/hospedagem do site | Login do Samuel | Serviço previsto/documentado; conta e projeto ativos não foram verificados |
| Bitwarden | Samuel | Cofre de segredos | Conta do Samuel | Política documentada; não foi feita auditoria da conta |

## Repositórios e projetos

| Repositório/projeto | Classificação | Dono/conta | Finalidade e estado |
|---|---|---|---|
| `SamAlencar/vtx-core` | Núcleo VTX | Conta GitHub SamAlencar | Fonte da verdade do processo, backlog e conhecimento; não é repositório de cliente |
| `SamAlencar/4medco-med-hub` | Piloto interno | Conta GitHub SamAlencar | Produto piloto med-hub; privado conforme README do projeto; não classificar como cliente pagante |
| `SamAlencar/vtx-systems-site` | Projeto interno VTX | Conta GitHub SamAlencar | Site institucional da VTX; repositório privado referenciado em `projects/README.md`; não é repositório de cliente |
| `plataforma-projetos` / `vtx-acompanhamento` | Projeto interno legado | Conta/repositório externo a confirmar | A documentação descreve a plataforma e cita `vtx-acompanhamento` como nome provisório; existência e permissões atuais não foram verificadas |
| `sandbox-impeccable`, `sandbox-trail-code` | Sandboxes internos | VTX | Pilotos de ferramentas; explicitamente não são repositórios de clientes |
| Repositórios de clientes | Inventário pendente | A confirmar por cliente | A política exige um repositório próprio por cliente. Nenhum repositório de cliente foi identificado no inventário documental consultado; isso não prova inexistência fora do vtx-core |

## Limites e validação pendente

- Este documento é um inventário documental, não uma leitura de permissões, sessões, billing ou secrets das contas.
- Não registrar e-mail de login, senha, token, chave, URL privada com credencial, dado pessoal de cliente ou conteúdo de `.env`.
- Para cada novo cliente, registrar apenas identificador do projeto, repositório, dono da conta, finalidade, responsável operacional e referência segura de onde o acesso é gerido. Não copiar a credencial.
- A confirmação de repositórios de clientes e permissões efetivas depende de inventário explícito do Samuel ou de evidência autorizada por projeto; não presumir que projetos-piloto sejam clientes.
- Conta nova, credencial nova, permissão nova, compartilhamento externo ou escrita em serviço externo é A2 individual do Samuel. Este mapa não concede autorização.

## Referências

- [Google Workspace: Gmail, Drive, Agenda e Meet](../ferramentas/comunicacao/google-workspace.md).
- [Projeto interno: plataforma de acompanhamento](../projetos-internos/plataforma-acompanhamento.md).
- [Projetos e isolamento por cliente](../../projects/README.md).
- [Cofre de segredos para agentes](../seguranca/cofre-de-segredos.md).
- [Contas de serviço](contas-de-servico.md).
- [Governança e aprovações](../processos/governanca-e-aprovacoes.md).
