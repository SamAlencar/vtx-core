# VTX-153 — evidência de fechamento da importação de arquivos (2026-12-16)

Base: main `025e7a14ac569f8dc908ac7854ff098c3b60895a` (74 pendentes,
pós-merge do PR #519/VTX-151), conferida pela API; produção iniciada
sobre `f4e648d7` (75 pendentes) e reaplicada sobre a base nova. Sem branch ou PR prévio da VTX-153.

## Aceite do mestre, item a item

- **Matriz formato × ferramenta × licença:** tabela em
  `knowledge/engenharia/importacao-arquivos.md` para DWG, DXF, PDF, DOCX e
  XLSX, com caminho adotado (biblioteca padrão do Python, licença PSF),
  candidata ou rejeitada (LibreCAD GPL-2.0 só em processo separado, ezdxf
  MIT, pypdf BSD-3-Clause, PyMuPDF AGPL-3.0 rejeitado para embutir,
  python-docx MIT, openpyxl MIT) e decisão por formato. Licença candidata
  não é adoção: nenhuma dependência nova entrou.
- **DWG só leitura:** DWG entra como anexo somente-leitura (versão pela
  magia `AC10xx`, tamanho, SHA-256), nunca interpretado nem convertido
  neste caminho; prévia 2D só com ferramenta aberta em processo separado.
- **Exemplo de extração:** `core/importacao/` (`extrair_arquivo` e
  `extrair_bytes`) exercitado em `tests/test_importacao_arquivos.py` com
  arquivos sintéticos gerados em tempo de execução nos cinco formatos:
  DXF devolve entidades, camadas e textos TEXT/MTEXT; PDF devolve o texto
  dos fluxos sem OCR; DOCX devolve parágrafos; XLSX devolve folhas com
  valor em cache, sem recalcular fórmula.
- **Fail-closed:** recusas com código estável para arquivo vazio, formato
  desconhecido, extensão divergente do conteúdo, PDF protegido, DXF
  binário, XML com DTD/entidade (XXE, inclusive em UTF-16/32), macro,
  zip-bomb por razão de compressão, fluxo de PDF descomprimido acima do
  teto e caminho fora do pacote. Limites: 25 MiB de entrada, 2.000
  entradas ZIP, 100 MiB descomprimidos (ZIP e fluxos de PDF), 10 MiB por
  parte XML e 1.000.000
  de caracteres de texto com truncamento avisado.

## Verificação do produtor

- `PYTHONPATH=core python3 -m unittest tests.test_importacao_arquivos`:
  16 testes, todos verdes localmente (extração, recusas e contrato do
  documento/INDEX/roteamento).
- INDEX (item 112 e intenção; renumerado pelo revisor na ressincronização, item 111 é dos golden paths da VTX-268) e `roteamento.json` (documento e intenção)
  no mesmo pacote; registro no `catalogo.yaml` fica na fila de curadoria
  da VTX-300 (`sem registro: 4` nomeado nos testes do catálogo, junto de
  VTX-063/VTX-156/VTX-062), sem reescrever contagens ou matriz da VTX-300.
- ROADMAP regenerado somente pelo gerador oficial
  `scripts/gerar_roadmap.py` no mesmo diff.
- Suíte completa, ruff e markdownlint ficam para o CI do PR; produtor não
  mescla o próprio PR.

## Limites nomeados

Arquivo real de cliente, conversão de DWG executada e OCR seguem fora do
aceite: conversão é processo separado e isolado (VTX-147, dependência com
runner já na main e fechamento formal próprio) e OCR é decisão própria.
Extração de PDF não promete ordem de leitura de layout complexo nem
assinatura; DOCX não promete estilo ou revisão; XLSX não promete
formatação nem recálculo. Sem A2 novo (`A2-2026-002` já registrada),
custo, conta, segredo, dado pessoal, publicação ou deploy.
