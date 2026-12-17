# Concepção de UI — etapa 1 do piloto plataforma-projetos

**Estado:** pronto para Samuel preencher. Nenhuma resposta do cliente foi preenchida ou presumida.

## Objetivo

Identificar, com seis respostas curtas, quem usa mais a plataforma, o contexto de uso e quais dimensões precisam de aprofundamento. Esta triagem não aprova layout, identidade visual, navegação nem comportamento final.

## Conceito de UX

Divulgação progressiva / funil de perguntas: primeiro escolhas simples (sim/não ou escolha única); só depois das respostas reais serão selecionadas as perguntas profundas pertinentes. Isso reduz carga cognitiva e evita pedir ao cliente decisões que ainda não são necessárias.

## Como abrir e preencher

Na raiz do repositório `SamAlencar/vtx-core`:

```bash
python scripts/formulario_concepcao_ui.py projects/plataforma-projetos/docs/concepcao-ui/descoberta-etapas.json --validar
python scripts/formulario_concepcao_ui.py projects/plataforma-projetos/docs/concepcao-ui/descoberta-etapas.json --etapa triagem --saida projects/plataforma-projetos/docs/concepcao-ui/etapa-1-triagem.html
```

1. Abra `etapa-1-triagem.html` no navegador.
2. Samuel responde pessoalmente; o gestor pode conduzir a conversa, sem sugerir respostas. Use o campo de comentário para explicar nuances.
3. Exporte JSON e Markdown pelos botões do formulário.
4. Preserve os arquivos exportados como artefatos da rodada; não substitua respostas antigas em silêncio.

O formulário é autônomo e não envia respostas a servidor. Não inclua segredos, credenciais ou dados pessoais desnecessários.

## Perguntas da etapa 1

1. A plataforma já tem identidade visual aprovada?
2. O uso principal precisa funcionar em smartphone/tablet além do computador?
3. É importante consultar muitos modelos, versões, objetos ou propriedades?
4. As páginas precisam de ferramentas próprias?
5. Existem produtos/telas de referência?
6. Qual papel será o usuário mais frequente?

## Critério de saída

- As seis perguntas obrigatórias foram respondidas por Samuel com o gestor.
- Comentários relevantes foram registrados.
- JSON e Markdown foram exportados e conferidos com Samuel.
- Respostas ausentes ou ambíguas ficam explicitamente pendentes; não são completadas por inferência.

## Próximas etapas — bloqueadas pela resposta real

A etapa 2 (aprofundamento) e a etapa 3 (direcionamento) **não foram geradas**. Depois de receber e revisar o artefato real da triagem, o gestor ajustará as perguntas e regras ao que Samuel indicou. O exemplo sintético não deve ser usado como resposta de entrada.

## Exemplo separado

Veja [exemplo-sintetico-etapa1.md](exemplo-sintetico-etapa1.md). Ele é explicitamente fictício e não representa a resposta de Samuel.

## Limites

Sem A2 nova, custo, publicação, envio externo, dado real ou decisão de produto. Esta triagem não substitui protótipo navegável, teste com usuário ou aprovação do desenho na etapa 1.5.
