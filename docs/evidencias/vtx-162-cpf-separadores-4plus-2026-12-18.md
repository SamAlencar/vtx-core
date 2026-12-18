# VTX-162 — sondagem sintética de CPF/CNPJ com 4+ separadores (18/12/2026)

## Base e escopo

- Repositório: `SamAlencar/vtx-core`.
- Base de trabalho: `c73e69ee980ff939655751236f98eaf789fcec2f` (branch principal informada para esta retomada).
- Continuação documental após PR #758, já incorporado.
- Única tarefa: VTX-162.
- Inspeção pelo conector GitHub; sem clone, checkout, execução local, publicação ou acesso a dados reais.

## Achado reproduzível, exclusivamente sintético

O validador existente `scripts/validar_dataset_fine_tuning.py` contém os padrões `cpf_formatado` e `cnpj_formatado` com classes de separadores limitadas a `{1,3}` em cada fronteira entre grupos. A sondagem identificou que quatro ou mais separadores repetidos na mesma fronteira não são cobertos por essa expressão.

Exemplo abstrato e inteiramente fictício de CPF com quatro pontos entre grupos:

```text
000....000....000....00
```

O mesmo mecanismo se aplica ao padrão agrupado de CNPJ. Não foi usado documento, titular, dado pessoal, segredo ou amostra real. O achado é uma lacuna de cobertura do padrão, não uma afirmação de que houve captura ou entrada de dado no dataset.

## Decisão desta rodada

A correção de código não foi enviada. A instrução exige `ruff` e testes antes do envio, mas a rota autorizada é somente o conector GitHub, que permite inspecionar e versionar arquivos, não executar esses comandos no ambiente do projeto. Não se substituiu a execução por suposição, nem se declarou CI como substituto de validação local prévia.

Esta PR é documental e registra a parcial nomeada; não altera o validador, os testes de implementação, o contrato técnico nem ativa captura. A correção executável permanece pendente até que ruff e os testes possam ser executados e revisados.

## Limites contra sobrebloqueio

A sondagem é restrita a CPF/CNPJ sintéticos. Não ampliar a regra para números em geral. Exemplos negativos que devem continuar aceitos quando usados como medidas/dimensões:

- `3000 mm`;
- `12345.678 mm`;
- `pixel_mm`;
- `piso`;
- `tipo_projeto`;
- `tipo_obra`.

A implementação futura deve rejeitar a variante de documento com 4+ separadores e preservar medidas, dimensões, tipos genéricos e unidades. Nenhum padrão adicional de telefone, cartão, IP ou outros identificadores está no escopo deste follow-up.

## Reconciliação e ROADMAP

- `backlog/projeto.yaml`: VTX-162 permanece `aguardando`; notas recebem o achado e a limitação de execução.
- `backlog/2026-12-18.yaml`: a entrada existente de VTX-162 recebe uma continuação, sem duplicar o ID.
- `knowledge/ROADMAP.md`: não foi editado manualmente. A tarefa permanece listada sem mudança de status, título ou entregável. A geração deve continuar exclusivamente por `scripts/gerar_roadmap.py`; o gerador não foi executado nesta rota.
- `registro/frequencia-acesso/2026-12.jsonl`: acrescentado um registro declarativo de arquivos efetivamente consultados/reutilizados, sem estimar visitas ou uso de produto.

## Reuso

Reutilizados o validador existente, o teste contratual existente, o contrato `knowledge/engenharia/ia/dataset-fine-tuning.md`, a evidência da rodada anterior, o esquema de frequência, o mestre e o diário. Não foi criado validador paralelo, novo conjunto de captura ou dado de teste persistido fora deste exemplo sintético documental.

## Parcial nomeada e pendências

VTX-162 continua **não concluída**, status `aguardando`. A pendência desta rodada é fechar o padrão CPF/CNPJ para quatro ou mais separadores repetidos, com regressão sintética e execução de ruff/testes antes de enviar código.

Pendências de Samuel permanecem inalteradas: lançamento, validação comercial e decisão de ativar captura. Também permanecem os gates jurídicos/consentimento, produto e qualidade descritos na evidência anterior. Sem A2, ativação, captura, dado real/pessoal, custo, publicação, segredo ou mudança administrativa.

O produtor não revisa nem mescla o próprio PR.
