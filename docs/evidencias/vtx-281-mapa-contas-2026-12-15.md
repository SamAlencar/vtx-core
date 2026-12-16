# VTX-281 — reconciliação do mapa de contas e acessos

Data: 15/12/2026  
Entregável: `knowledge/operacao/contas-e-acessos.md`

## Escopo

Reconciliar o mapa documental já integrado pelo PR #246 com a evidência atual do inventário de repositórios-clientes (VTX-255 / PR #467) e com a política de contas de serviço (VTX-292 / PR #464). Não consultar plataformas externas nem materializar credenciais.

## Mapeamento registrado

- **GitHub / repositórios:** conta proprietária, finalidade de núcleo, painel, pilotos e sandboxes; pilotos explicitamente separados de clientes.
- **Painel-central:** repositório e publicação GitHub Pages identificados; workflow, permissões e eventual secret não são declarados como auditados.
- **Google / Drive:** conta proprietária, finalidade de comunicação/arquivos/reuniões, pasta VTX e uso de conectores OAuth sem compartilhar senha; permissões por pasta/arquivo/conector permanecem não verificadas.
- **Supabase dev e Cloudflare Pages:** finalidade e local documentado de acesso registrados, sem alegar que projetos, contas ou permissões atuais estejam ativos.
- **Bitwarden:** finalidade e local de gestão descritos; existência, plano e permissões efetivas não foram verificados.
- **Contas de serviço:** nenhuma identidade técnica é declarada como provisionada. PR #464 é procedimento normativo e não evidência de login ou integração ativa.

## Inventário de clientes

A evidência da VTX-255 em `docs/evidencias/vtx-255-inventario-clientes-2026-12-15.md` confirma que o inventário operacional vazio é válido no estado atual fora dos pilotos: a fase de primeiros clientes ainda não gerou repositório de cliente e nenhum inventário operacional foi localizado no `vtx-core`. O inventário que vier a nomear clientes deve permanecer em local privado, fora deste repositório.

Os projetos `4medco-med-hub` e `plataforma-projetos` continuam classificados como internos/pilotos, não como clientes pagantes. A evidência não afirma que inexista algum repositório externo fora do fluxo controlado da VTX.

## Verificação automatizada

`tests/test_vtx281_contas_acessos.py` verifica os campos mínimos do mapa, presença dos principais serviços, estado/fonte do inventário de clientes, ausência de inferência de contas de serviço ativas, limites de verificação/A2 e ausência de padrões comuns de segredo.

## Limites e estado

Esta entrega é documental. Não houve login, consulta a tenant, leitura de permissões, sessões, billing ou secrets, criação de conta, alteração de acesso, compartilhamento ou escrita fora do GitHub. Nenhuma credencial ou dado de cliente foi adicionado.

A VTX-281 permanece **em andamento**: o mapa registra o que está documentado no núcleo e reconcilia o inventário de clientes gerados, mas a confirmação de eventuais contas/repositórios externos fora do fluxo controlado e a validação de permissões efetivas dependem de informação explícita e autorização do Samuel. Este PR não concede A2 e não presume autorização.
