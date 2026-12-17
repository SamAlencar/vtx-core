# VTX-252 — rota CI para varrer o histórico dos quatro repositórios (2026-12-17)

Pacote do produtor sobre a `main` do `vtx-core` em
`c7da43d0fe54577e97c587729959ea1d3c51c86a`, sem PR aberto no início da
rodada e sem duplicar VTX-158/162/051/203.
Estado entregue: **parcial nomeada, não concluída** — este pacote
entrega o mecanismo de
varredura; nenhuma varredura dos quatro históricos foi executada
nesta rodada e nenhum resultado de ausência de segredos é
reivindicado para eles.

## 1. O que já estava varrido e o que faltava

O histórico do próprio `vtx-core` já foi varrido no CI principal com
Gitleaks 8.30.1, checkout `fetch-depth: 0` e sem `--log-opts`: 572
commits, cerca de 7,72 MB, `no leaks found` (run `49115919251`, job
`151086027339`, commit avaliado
`6f1d3c65aff725489c240310fcd1ac1b756586e6`), registrado no plano
`docs/planos/2026-12-13-vtx-252.md` e nas notas do mestre.

Faltavam os históricos completos de:

- `SamAlencar/vtx-acompanhamento`
- `SamAlencar/plataforma-projetos`
- `SamAlencar/4medco-med-hub`
- `SamAlencar/painel-central`

Os quatro estão públicos temporariamente para o CI rodar, com secret
scanning e push protection habilitados (revalidação somente-leitura
da VTX-302 em
[vtx-302-primeiro-run-cobertura-2026-12-17.md](vtx-302-primeiro-run-cobertura-2026-12-17.md)).
Secret scanning do GitHub não substitui a varredura do histórico
completo com Gitleaks pedida no aceite da VTX-252.

## 2. Bloqueio local e rota escolhida

Na tentativa anterior desta mesma tarefa, clones completos dos quatro
repositórios foram obtidos localmente, mas uma verificação de
segurança do sistema sinalizou esse conteúdo clonado e proibiu
executar git, código, testes ou scanner dentro dele sem aprovação
expressa de Samuel. Esse bloqueio foi respeitado: os clones locais
não foram processados, nenhuma varredura local aconteceu e nenhuma
conclusão foi reivindicada a partir deles.

A rota desta entrega é o scanner rodando no CI do GitHub, onde o
checkout e a execução acontecem no runner, sem clone local processado
pelo produtor. É a mesma rota que já varreu o `vtx-core`, estendida
aos quatro alvos.

## 3. O workflow entregue

`.github/workflows/vtx-252-varredura-historico.yml`, seguindo o padrão
dos workflows somente-leitura existentes (ex.: cobertura da VTX-302):

- disparo somente manual (`workflow_dispatch`), sem agendamento;
- permissões mínimas `contents: read` no workflow e no job, sem
  segredo configurado e sem nenhuma escrita;
- matriz com exatamente os quatro repositórios acima e
  `fail-fast: false`, para um achado não esconder os demais;
- checkout fixado por SHA (`actions/checkout` v7.0.1, como o
  repositório já faz) de cada alvo com `fetch-depth: 0` — histórico
  completo, todas as branches e tags — e `persist-credentials:
  false`;
- Gitleaks fixado na versão 8.30.1, mesma da varredura do `vtx-core`,
  baixado da release oficial com SHA-256 conferido
  (`551f6fc83ea457d62a0d98237cbad105af8d557003051f41f3e7ca7b3f2470eb`,
  o mesmo já fixado no workflow principal) antes de extrair e rodar;
- `gitleaks detect --no-banner --redact` sem `--log-opts`, examinando
  o histórico Git completo de cada alvo.

Saída sanitizada: a saída bruta do scanner e o relatório JSON ficam
em arquivos temporários do runner, nunca são impressos nem sobem como
artefato, e são apagados no próprio job. O log e o resumo do run
mostram só repositório, HEAD, contagem de commits, contagem de
achados e, por achado, regra e commit agrupados com contagem. Valor
de segredo, trecho casado, arquivo e linha nunca são impressos.
Achado presente reprova o job daquele repositório; erro do scanner
também reprova, sem despejar o log bruto.

O contrato é protegido por
`tests/test_vtx252_varredura_historico.py`: escopo exato dos quatro
repositórios, disparo só manual, permissões mínimas sem escrita,
`fetch-depth: 0` sem credencial persistida, versão e checksum
fixados com verificação antes da extração, redaction ligada, saída
sanitizada e parcial nomeada sem resultado reivindicado.

## 4. Pendências nomeadas (parcial, não concluída)

- **Disparo pós-merge e relatório dos resultados**: o workflow só
  existe na `main` depois do merge deste PR, revisado de forma
  independente. O disparo manual e o registro sanitizado dos
  resultados (repositório, HEAD, commits, contagens por regra) vêm
  em rodada seguinte da coordenação. Até lá, a VTX-252 segue
  `em andamento` e nenhuma ausência de segredos nos quatro históricos
  é afirmada.
- **Escopo de repositórios de clientes (dono: Samuel)**: definir se
  há repositórios de clientes além destes quatro e como varrê-los —
  a lista de repositórios instalados não identifica quais são de
  clientes e este workflow não acessa repositório privado sem
  credencial, que não foi criada aqui.
- **Rotação de eventual achado (dono: Samuel, A2)**: se a varredura
  encontrar segredo real, a rotação/revogação é decisão A2 de Samuel,
  registrada de forma sanitizada, sem expor o valor.

Sem A2 executada, custo, publicação, segredo, dado pessoal ou mudança
administrativa nesta rodada. ROADMAP sem mudança de status ou
contagem (VTX-252 segue pendente); paridade do gerador conferida pelo
gate de CI, sem edição manual do gerado. Produtor não mescla nem
revisa o próprio PR.

## Declaração de reuso

Reaproveitados sem alteração de comportamento: o passo de Gitleaks
8.30.1 com SHA-256 fixado do workflow principal `testes.yml` (mesma
versão, mesmo checksum, mesma ordem baixar–conferir–extrair–rodar), o
padrão somente-leitura de
`.github/workflows/vtx-302-auditar-superficies.yml` (permissões
mínimas, action fixada por SHA, disparo manual) e as evidências da
VTX-302 como fonte do estado dos quatro repositórios. O código novo é
só o workflow da matriz, o resumo sanitizado embutido nele, o teste
de contrato e esta reconciliação. Os clones locais sinalizados da
tentativa anterior não foram reusados nem processados.
