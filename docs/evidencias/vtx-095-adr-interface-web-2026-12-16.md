# VTX-095 — ADR proposto: interface web com acesso restrito (2026-12-16)

Status: **proposta — parcial nomeada**. A tarefa segue `aguardando`: o
portão do aceite é Samuel aprovar o serviço e qualquer custo (decisão
A2), e nenhuma ativação, conta, cartão, deploy ou publicação foi feita.
Este documento entrega tudo o que não depende dessa aprovação: contexto,
requisitos, comparação das opções nomeadas no backlog (limites, termos
e cartão), recomendação e as condições de ativação. Com a decisão de
Samuel registrada, o ADR aceito deve ser gravado no entregável
`vtx-acompanhamento/docs/adr/` e só então a VTX-096 (estrutura, login
restrito e portfólio) pode começar.

Tarefa: Plataforma — ADR da interface web com acesso restrito (fase
F11, prioridade 104, tamanho P; depende de VTX-117, concluída e
mesclada; VTX-090 também concluída).

## Contexto e requisitos derivados do aceite

- A interface (VTX-096 a VTX-092) lê o mesmo JSON privado do painel
  (VTX-089), sem backend; "sem login = bloqueio" (nota da VTX-096).
- O conteúdo é interno (portfólio, fases, conexões, aprovações). Os
  repositórios estão públicos temporariamente para o CI rodar, então
  nenhum dado real pode ir para uma URL pública: o relatório real do
  painel Markdown hoje fica local, fora da árvore Git (VTX-090).
- Logo, o requisito central não é hospedar arquivos estáticos — é
  garantir que **toda** URL do site (produção, previews e domínio
  próprio, se houver) exija login de pessoas nomeadas antes de servir
  qualquer byte do conteúdo.
- Site estático + login, sem custo novo sem aprovação, sem segredo no
  pacote publicado: tudo o que for embutido no build é visível para
  quem passar pelo login, então o JSON publicado não pode conter
  credencial, `segredo_ref` resolvido nem dado pessoal desnecessário.
- A decisão A2-2026-001 (14/12/2026) removeu somente o gatilho de 3
  clientes pagantes; ela não aprova serviço, cartão nem custo.

## Opções comparadas (consulta em 2026-12-16; rever na ativação)

### A. Cloudflare Pages (Free) + Cloudflare Access / Zero Trust (Free)

- Pages Free: 500 builds/mês, 1 build por vez, timeout de 20 min,
  20.000 arquivos por site, 25 MiB por arquivo, 100 projetos por
  conta; requisições a arquivos estáticos gratuitas e sem limite
  publicado de banda. Sem cartão para o Pages em si.
- Access (Zero Trust Free): US$ 0 para até 50 usuários; acima disso,
  pay-as-you-go a US$ 7/usuário/mês **para todos os assentos** (o 51º
  usuário não é um acréscimo pequeno); logs retidos por até 24 h no
  Free; suporte comunitário.
- **Cartão exigido mesmo no Free**: o onboarding do Zero Trust pede
  escolher o plano e informar dados de pagamento; no plano Free não há
  cobrança, mas a etapa não é pulável. É exatamente o tipo de passo
  que o portão A2 reserva a Samuel.
- Login sem provedor externo: PIN de uso único por e-mail (expira em
  10 min, uso único, só é enviado a e-mails permitidos pela política)
  ou o próprio provedor da Cloudflare; provedor externo (Google etc.)
  é opcional depois.
- Armadilha documentada: o botão "Enable access policy" do Pages
  protege **só os previews** (`<hash>.<projeto>.pages.dev`), que por
  padrão são públicos; o domínio de produção `<projeto>.pages.dev` e
  um eventual domínio próprio precisam de políticas Access próprias e
  separadas. Ativar só o botão e publicar dado real vazaria a
  produção.
- Samuel já criou projeto(s) Cloudflare Pages para o preview do site e
  o med-hub (VTX-154/F13), mas os nomes não foram informados e este
  ADR não presume reuso de conta ou projeto.

### B. Vercel Hobby (Free) + Vercel Authentication

- Hobby: US$ 0, 100 GB de transferência, 1 milhão de requisições CDN,
  100 deploys/dia, 1 build por vez; estourar limite em geral pausa o
  recurso por 30 dias.
- **Senha compartilhada não existe no Hobby**: Password Protection é
  add-on pago do Pro (US$ 20/projeto/mês) ou recurso Enterprise. No
  Hobby resta a Vercel Authentication, que só deixa passar usuários
  Vercel com acesso ao time/projeto — cada pessoa autorizada precisa
  de conta Vercel, e a proteção padrão (Standard) cobre previews, não
  o domínio de produção.
- **Termos**: o Hobby é restrito a uso pessoal e não comercial
  ("personal or non-commercial use", Termos de Serviço, seção do plano
  Hobby). A nota original do backlog supunha "uso interno não
  comercial", mas a interface é ferramenta de operação da VTX, empresa
  de Samuel; apoiar a operação nela no Hobby é risco de termo, com
  desligamento possível sem aviso. Não é base segura para o aceite.

### C. Vercel Pro + Password Protection

- Resolve senha e termos, mas custa: Pro a partir de US$ 20/mês mais
  US$ 20/mês por projeto protegido, com cartão. Custo recorrente novo
  para um painel interno de uma pessoa — desproporcional frente à
  opção A, e igualmente dependente de aprovação A2.

### D. Não publicar (manter painel Markdown local)

- Custo zero e risco zero de exposição; é o estado atual que funciona
  (VTX-090/VTX-117). Perde a interface web das VTX-096 a VTX-092, que
  ficam bloqueadas atrás desta decisão. É a opção de recuo se Samuel
  não quiser cartão em serviço nenhum agora.

## Recomendação

**Opção A — Cloudflare Pages + Access nos planos Free**, condicionada
à aprovação A2 de Samuel para (1) ativar o Zero Trust Free na conta
dele, (2) informar o meio de pagamento que o onboarding exige mesmo
com cobrança de US$ 0, e (3) nomear os e-mails autorizados na política
Allow. É a única opção gratuita que entrega login de verdade para
pessoas nomeadas sem conta no provedor, sem restrição de uso pessoal
nos termos e com limites muito acima do tamanho deste painel.

Condições de ativação (para a VTX-096, depois da decisão):

1. Proteger as três superfícies antes de qualquer dado real: previews
   (`*.<projeto>.pages.dev`), produção (`<projeto>.pages.dev`) e
   domínio próprio, se existir — políticas Access separadas, conforme
   a documentação oficial citada abaixo.
2. Política Allow só com e-mails nomeados por Samuel; nada de "todos
   os e-mails válidos" nem bypass. Login inicial por PIN de uso único
   ou provedor da Cloudflare.
3. Teste negativo registrado como evidência: sem login, produção e um
   preview respondem com a tela de login (não com o conteúdo); com
   e-mail não autorizado, acesso negado.
4. Build sem segredo: JSON publicado sem credencial, sem
   `segredo_ref` resolvido e sem dado pessoal além do necessário;
   fonte e data da coleta no cabeçalho, como no painel Markdown.
5. Rever limites, termos e preço na data da ativação; se algo tiver
   mudado para custo ou cartão com cobrança, voltar a Samuel antes de
   ativar. Teto de assentos: ao passar de 50 usuários, nova decisão
   A2 (o salto é para US$ 7 × todos os assentos).
6. Gravar o ADR aceito em `vtx-acompanhamento/docs/adr/` citando a
   decisão de Samuel; este arquivo é a proposta e a evidência da
   parcial.

## Decisão pedida a Samuel (A2)

1. **Aprovar a opção A** (recomendada): ativar Cloudflare Pages +
   Access Free, com cartão informado por ele no onboarding do Zero
   Trust e cobrança de US$ 0 enquanto ficar nos limites; nomear os
   e-mails autorizados.
2. **Escolher a Vercel**: implica Pro + Password Protection com custo
   recorrente (opção C) ou assumir o risco de termo do Hobby (opção
   B, não recomendada).
3. **Manter local** (opção D): VTX-095 a VTX-092 seguem aguardando, sem
   custo nem exposição, e o painel Markdown continua sendo a interface.

## Fontes oficiais consultadas em 2026-12-16

- Cloudflare Pages, limites por plano:
  <https://developers.cloudflare.com/pages/platform/limits>
- Cloudflare Zero Trust, onboarding e dados de pagamento no Free:
  <https://developers.cloudflare.com/cloudflare-one/setup>
- Cloudflare Access, PIN de uso único por e-mail:
  <https://developers.cloudflare.com/cloudflare-one/integrations/identity-providers/one-time-pin/>
- Cloudflare Pages, previews públicos por padrão e escopo do botão de
  Access: <https://developers.cloudflare.com/pages/platform/known-issues>
- Vercel, Password Protection fora do Hobby (Pro/Enterprise):
  <https://vercel.com/changelog/deployment-protection-is-now-enabled-by-default-for-new-projects>
  e <https://vercel.com/pricing>
- Vercel, restrição do Hobby a uso pessoal/não comercial: Termos de
  Serviço da Vercel, seção do plano Hobby (versão de 19/10/2026,
  conferida via fontes secundárias datadas de novembro/dezembro de
  2026; rever o texto oficial na ativação).

Limites e preços de planos gratuitos mudam; nenhum número acima é
promessa do provedor. Nenhuma conta foi criada, nenhum serviço foi
ativado e nenhum dado real foi publicado para produzir este ADR.
