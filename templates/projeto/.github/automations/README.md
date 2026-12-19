# Automações de agente — VS Code e Cursor

Fonte única: os três arquivos `.automation.md` têm o mesmo prompt e a
mesma periodicidade nas superfícies `.github/automations/` (VS Code) e
`.cursor/automations/` (Cursor), no core e no template de projeto.
Paridade é travada por teste; editar uma superfície sem a outra quebra o CI.

## VS Code

Na janela Agents, abra **Automations**, escolha **Import Automation** e
selecione o arquivo `.automation.md` desejado de `.github/automations/`.
Revise nome, prompt e agenda, escolha workspace, agente, modelo e a
permissão mínima somente-leitura, rode uma vez manualmente e só então
ative a agenda. Importar não ativa sozinho e o arquivo não carrega
workspace, modelo nem permissões.

## Cursor

O Cursor tem automações agendadas de agente na nuvem, criadas em
cursor.com/automations, na janela Agents ou com `/automate` numa sessão.
Não há importação documentada de arquivo do repositório equivalente à do
VS Code: use o arquivo de `.cursor/automations/` como fonte do prompt e
da periodicidade (cron no cabeçalho), cole o corpo como prompt, configure
o gatilho Scheduled com a mesma expressão, desligue criação de PR e
ferramentas de escrita, e teste uma execução antes de deixar agendado.
Execuções na nuvem podem consumir uso do plano; confira antes de ativar.

As três automações são somente-leitura por prompt: quadro do dia
(seg–sex 08:00), manutenção da base (seg 09:00) e retrospectiva de etapa
(sex 17:00), horário local de quem importa. Agente analisa e propõe;
Samuel decide; escrita segue o fluxo normal de evento, PR e revisão.

## Bolinhas de status no painel de acompanhamento

Requisito de concepção registrado em 2026-12-19, sem redesenho antes do
desenho aprovado: duas bolinhas no topo do painel, uma da automação
diária (quadro do dia) e outra da semanal (manutenção da base e
retrospectiva). Verde em dia, amarela precisando de atenção, vermelha
desatualizada. Cada execução emite registro estruturado com última
execução e resultado, aplicado pelo orquestrador como evento; o painel
só lê esse registro e deriva a cor pela idade e pelo resultado, nunca
inventa verde sem execução registrada.
