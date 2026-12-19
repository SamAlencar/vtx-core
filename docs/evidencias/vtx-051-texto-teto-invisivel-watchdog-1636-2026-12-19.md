# VTX-051 — texto de concepção com teto, sem controle/invisível e sem eco (2026-12-19)

Parcial nomeada (não concluída, `em andamento` preservado), produtor
Devi nos bastidores no watchdog das 16:36, regra da vaga do
orquestrador: pacote inteiro sem abrir PR, sobre a main `408fe457`
(merge do #844), com o PR #845 (VTX-248) aberto pela vaga e intocado.
Autorização expressa de Samuel em 2026-12-19 para trabalhar da árvore
baixada e enviar pela API helper.

## Lacuna reproduzida (só sintético, antes da correção)

Sondagem sobre a main reproduziu no validador oficial
`scripts/formulario_concepcao_ui.py` (o mesmo da triagem/descoberta da
VTX-051):

1. Título de configuração com controle (NUL), bidi (U+202E, que
   inverte a leitura), largura zero (U+200B), não atribuído (Cn) e
   uso privado (Co) era aceito e entrava no HTML gerado.
2. Descrição/resposta livre sem teto: 200.000 caracteres aceitos,
   embora campo de concepção registre decisão curta e o artefato
   exportado/trilha vire depósito editável à mão.
3. Resposta `texto_livre` com bidi/controle era aceita e seguia para
   respostas/trilha do direcionamento.
4. Erro de resposta fora do domínio ecoava o valor verbatim
   (token sintético colado voltava para a saída/log), e chave
   desconhecida/tipo/conceito/etapa ecoavam entrada arbitrária,
   inclusive com controle.

## Correção (mesmo validador, sem sobrebloquear)

- `_texto` fail-closed: teto de 2.000 caracteres para texto de
  configuração/descoberta e 10.000 multilinha para resposta livre;
  recusa controle (exceto quebra/tabulação na resposta livre), bidi,
  invisível/formatador que falsifica leitura, Cn, Co, Cs, Zl e Zp.
  Acento combinante e seletor de variação de emoji seguem aceitos;
  teto exato e multilinha legítima são controles da regressão.
- Erros não ecoam valor: resposta fora do domínio e comparação de
  regra omitem o valor; chave/tipo/conceito/pergunta/etapa só aparecem
  como rótulo slug seguro ou `<omitido>`.
- Guia `knowledge/processos/concepcao-ui-formularios.md` nomeia teto e
  recusa na seção de segurança/limites.
- Regressão nova
  `test_texto_controle_invisivel_e_teto_rejeitados_sem_eco` em
  `tests/test_formulario_concepcao_ui.py` (7 recusadas de título, 3
  controles, resposta livre aceita no teto/multilinha e recusada
  acima/com bidi/controle, sem eco).

## Evidência local

- Exemplos versionados seguem válidos: configuração genérica,
  descoberta genérica e descoberta do piloto plataforma-projetos.
- `python3 -m unittest tests.test_formulario_concepcao_ui
  tests.test_vtx051_triagem_etapa1`: 33/33 OK.
- `py_compile` do validador OK; ruff indisponível local declarado, CI
  integral na revisão independente da HEAD exata.
- ROADMAP regenerado pelo gerador e idêntico ao versionado (status
  inalterado), fora do diff.

## Declaração de reuso

Reaproveitados: validador e suíte existentes da VTX-051, exemplos
genérico/descoberta/piloto como controles de não sobrebloqueio, guia de
concepção, backlog mestre/diário e registro de frequência em união.
Consultados sem reaproveitamento direto: skill de mudança oficial no
GitHub e conector GitHub VTX (rota de escrita), estado das frentes.
Lacuna procurada e não encontrada: teto/contrato de texto já declarado
para o formulário — por isso entrou no mesmo validador e no guia.

## Pendência nomeada inalterada

Donos Samuel/capacidades reais: triagem e desenho aprovado por Samuel
como cliente (aprovar triagem não aprova a tela), visualização 3D,
persistência/identidade/storage, parser IFC real, Tekto/LLM reais e
ações executáveis no front do piloto. Sem A2/custo/publicação/segredo/
dado real ou pessoal/mudança administrativa; só sintético.
