# VTX-162 — revalidação e reconciliação (18/12/2026)

## Estado e base verificada

Revalidação por GitHub API, sem clone: `main` em
`0808ffa4f138fdefac895e837a7d31ef9eae7f63`. O aceite técnico executável já está implementado e revisado;
não há PR aberto da VTX-162. As PRs históricas da tarefa estão mescladas:

- [PR #634 — preparação do dataset](https://github.com/SamAlencar/vtx-core/pull/634),
  merge em 17/12/2026.
- [PR #656 — primeiro endurecimento fail-closed](https://github.com/SamAlencar/vtx-core/pull/656),
  merge em 17/12/2026.
- [PR #671 — segundo endurecimento fail-closed](https://github.com/SamAlencar/vtx-core/pull/671),
  merge em 17/12/2026.

A HEAD final de implementação da PR #671 é
`882153da7a0f7e92b32606008b7b04e33137b442`. Consulta de check-runs
nessa HEAD: **22/22 concluídos com sucesso**, incluindo `unittest`,
`lint-python`, `qualidade`, `ci-required` e os demais jobs. Nenhum
status de commit separado foi apresentado (0 statuses); a evidência
positiva são os 22 check-runs verdes.

## Aceite técnico já entregue

- Esquema versão 1 do par pedido → ação no IFC, contexto pseudonimizado,
  função de domínio versionada, resultado e metadados mínimos.
- Opt-in separado e explícito, sem consentimento presumido.
- Anonimização, opt-out/revogação, retenção limitada e exclusão.
- Curadoria, qualidade, vieses e exemplo sintético validável.
- Validador fail-closed e testes contratuais, endurecidos em duas rodadas
  com mutações sintéticas, incluindo tipos inválidos, JSON duplicado/
  não finito/aninhado, identificadores e segredos ofuscados, datas e
  cronologia.
- Evidências anteriores: preparação, primeiro endurecimento e segundo
  endurecimento, com declarações de reuso.

Arquivos técnicos mantidos/reutilizados:
`knowledge/engenharia/ia/dataset-fine-tuning.md`,
`scripts/validar_dataset_fine_tuning.py`,
`tests/test_vtx162_dataset_fine_tuning.py`,
`knowledge/catalogo.yaml`, `knowledge/roteamento.json` e
`knowledge/INDEX.md`.

## Reconciliação

- `backlog/projeto.yaml`: VTX-162 continua `aguardando`; notas
  registram as três entregas e a revalidação atual.
- `backlog/2026-12-17.yaml`: histórico e as três parciais anteriores
  preservados, sem duplicar ID.
- `backlog/2026-12-18.yaml`: uma entrada de revalidação desta rodada.
- `knowledge/ROADMAP.md`: VTX-162 continua listada em F13; status,
  título e entregável não mudaram. Nenhuma edição manual no ROADMAP:
  regeneração local não é possível pela rota GitHub-only; a paridade
  segue coberta pelo gate automatizado de qualidade no CI.

## Frequência de acesso

Registro acrescentado em `registro/frequencia-acesso/2026-12.jsonl`,
ID `2026-12-18-vtx-162-produtor-revalidacao`. Registra os arquivos
efetivamente consultados/reutilizados nesta rodada; não estima visitas,
usuários, eventos de produto ou volume de uso. Na primeira leitura da
main (SHA `0808ffa4`), o JSONL tinha 277 linhas e 7 registros históricos
da VTX-162. Durante a preparação, a main avançou para `5497da97`; dois
registros concorrentes foram preservados na sincronização em união.
Na base atual da PR havia 279 linhas antes deste registro; total atual
280 linhas.

## Declaração de reuso

Reutilizados, sem duplicar: documento de contrato, validador, teste,
catálogo/roteamento/INDEX, evidências anteriores, mestre, diários,
ROADMAP e esquema de frequência. Não foi criado segundo validador nem
um segundo pacote de captura. Esta PR acrescenta somente revalidação,
reconciliação do diário/mestre e trilha de acesso.

## Parcial nomeada — bloqueio exato e donos

A VTX-162 **não está concluída**. O aceite técnico de preparação está
entregue; a captura e o fine-tuning não podem ser ativados nesta frente:

- **Samuel:** lançamento/validação comercial (adiada até 3 clientes
  pagantes), decisão de ativar captura e eventual provedor/custo.
- **Advogado + VTX-160; encarregado VTX-083:** consentimento final e
  governança jurídica.
- **Produto:** captura somente após opt-in, anonimizador na origem,
  vínculo pessoa↔registros fora do dataset, opt-out, expurgo e acesso
  restrito.
- **Qualidade / VTX-163:** primeiro lote real validado e evals aprovadas
  antes de qualquer uso do modelo.

Sem A2, captura, dado real/pessoal, custo, publicação, segredo ou
mudança administrativa. O produtor não revisa nem mescla o próprio PR.

## Correção do revisor independente (PR #758)

Sondagem só com sintético na HEAD despachada encontrou variantes do
mesmo mecanismo escapando do validador fail-closed, fechadas neste PR
no mesmo validador, sem captura nem dado real: caractere invisível de
formato (word joiner, soft hyphen, seletor de variação) e e-mail
`[at]`/`(at)`/`[.]`/`(dot)`; CPF/CNPJ com separador repetido, vírgula,
barra vertical ou travessão; telefone com ponto ou grupo do 9 separado;
CEP com hífen repetido; domínio nu sem caminho, IP, par de coordenadas
e cartão agrupado ou contínuo; `Bearer:` sem espaço, segredo com
prefixo `sk_live_`/`gho_`/`glpat-`/`whsec_`, cabeçalho de chave privada
e senha atribuída; chave identificadora `passaporte`, `cnh`,
`data_nascimento`, `contato`, `pix`, `cartao`, `cvv`, `iban`,
`agencia`, `obra`, `projeto`, `cidade`, `bairro`, `rua`, `tel`, `cel`,
`documento`, `empreendimento` e `condominio`. Sem sobrebloquear
dimensão, versão `1.2.3`, arquivo `parede.ifc`, `tipo_projeto`,
`tipo_obra`, `pixel_mm` nem `piso` (sondagem local do revisor; ruff
indisponível local declarado, lint no CI). Documento de contrato §4
atualizado na mesma regra. Parcial nomeada e donos inalterados:
VTX-162 continua `aguardando`, sem A2, captura, custo, publicação,
segredo ou dado real/pessoal.
