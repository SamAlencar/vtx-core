# Importação de arquivos: DWG/DXF só leitura e extração de PDF, DOCX e XLSX (VTX-153)

Importar arquivo de projetista sem executar o conteúdo dele e sem embutir
ferramenta de licença incompatível. O caminho adotado usa só a biblioteca
padrão do Python (`core/importacao/`), sem dependência nova; ferramenta
externa só entra depois, com pin, licença registrada e auditoria, e
conversão de formato proprietário só em processo separado e isolado
(VTX-147).

## Conceitos

- **Detecção por conteúdo, não por extensão.** A magia/estrutura do arquivo
  decide o formato; extensão divergente do conteúdo é recusada, porque
  renomear arquivo não pode mudar o caminho de importação.
- **Somente-leitura de verdade.** Nada do arquivo é executado: macro,
  fórmula, link externo e script embutido nunca rodam neste caminho.
  Em XLSX lê-se o valor em cache gravado pela planilha, sem recalcular.
- **DWG é anexo somente-leitura.** O DWG não é interpretado nem convertido
  aqui; registra-se versão, tamanho e hash para rastreabilidade. Prévia 2D
  só com ferramenta aberta em processo separado, sem embutir código dela.
- **Fail-closed.** Limite estourado, pacote suspeito ou XML com DTD recusa a
  importação inteira com código estável; nunca importa "o que deu".

## Matriz formato × ferramenta × licença

| Formato | Caminho adotado agora | Ferramenta candidata ou rejeitada | Licença | Decisão |
|---|---|---|---|---|
| DWG | anexo somente-leitura (versão, tamanho, hash) na biblioteca padrão | LibreCAD para prévia 2D em processo separado, sem embutir código | GPL-2.0 (LibreCAD); PSF (biblioteca padrão) | não interpretar nem converter neste caminho |
| DXF | pares de códigos de grupo na biblioteca padrão (entidades, camadas, TEXT/MTEXT) | ezdxf, se um dia for preciso geometria completa | MIT (ezdxf); PSF (biblioteca padrão) | DXF em texto adotado; DXF binário recusado |
| PDF | texto dos fluxos (FlateDecode, Tj/TJ) na biblioteca padrão, sem OCR | pypdf como candidata; PyMuPDF rejeitado para embutir | BSD-3-Clause (pypdf); AGPL-3.0 ou comercial (PyMuPDF) | PDF protegido recusado; OCR fora do aceite |
| DOCX | ZIP + XML na biblioteca padrão (parágrafos, tabulações, quebras) | python-docx, se um dia for preciso estilo/numeração | MIT (python-docx); PSF (biblioteca padrão) | macro recusada, nunca executada |
| XLSX | ZIP + XML na biblioteca padrão (folhas, textos compartilhados, valor em cache) | openpyxl, se um dia for preciso formatação/gráfico | MIT (openpyxl); PSF (biblioteca padrão) | fórmula não recalcula; link externo ignorado |

Licença candidata não é adoção: ezdxf, pypdf, python-docx e openpyxl só
entram com pin exato, registro no catálogo de ferramentas e as validações
de supply chain (VTX-273/VTX-274). Enquanto a biblioteca padrão cobre o
aceite, nenhuma dependência nova é justificada.

## Metodologia

1. Conferir tamanho (teto de 25 MiB) e detectar o formato pelo conteúdo.
2. DWG: registrar anexo somente-leitura e parar; nunca converter aqui.
3. DXF em texto: ler pares de códigos de grupo; coletar entidades, camadas
   e textos TEXT/MTEXT. DXF binário é recusado com código próprio.
4. PDF: recusar protegido por senha; extrair texto dos fluxos sem OCR,
   com teto de 100 MiB para o total descomprimido dos fluxos (bomba de
   descompressão é recusada sem materializar o conteúdo inteiro).
   PDF só de imagem devolve aviso explícito de nenhum texto extraível.
5. DOCX/XLSX: abrir o ZIP com limites fail-closed — no máximo 2.000
   entradas, 100 MiB descomprimidos, razão de compressão até 200, sem
   caminho fora do pacote, sem link simbólico, sem entrada duplicada ou
   protegida e sem macro. XML com DTD/entidade é recusado (XXE) em
   qualquer codificação comum (UTF-8/16/32) e cada
   parte XML tem teto de 10 MiB.
6. Devolver texto limpo (sem caracteres de controle), metadados
   (nome, tamanho, SHA-256, ação somente-leitura) e avisos; texto acima de
   1.000.000 de caracteres é truncado com aviso, nunca em silêncio.
7. Arquivo real de cliente só entra pelo fluxo do produto, com isolamento
   entre inquilinos e armazenamento privado; este documento e os testes
   usam apenas arquivos sintéticos gerados em tempo de execução.

## Exemplo de extração

```python
from importacao import extrair_arquivo

resultado = extrair_arquivo("quantitativos.xlsx")
print(resultado.formato)     # "xlsx"
print(resultado.texto)       # folhas e linhas em TSV, valor em cache
print(resultado.metadados)   # nome, tamanho, sha256, folhas, ação
print(resultado.avisos)      # ex.: links externos ignorados
```

O exercício completo, com os cinco formatos e as recusas, está em
`tests/test_importacao_arquivos.py`: DWG vira anexo com versão detectada,
DXF devolve entidades/camadas/textos, PDF devolve o texto dos fluxos,
DOCX devolve parágrafos e XLSX devolve folhas com valor em cache sem
recalcular fórmula. As recusas cobrem arquivo vazio, formato desconhecido,
extensão divergente, PDF protegido, DXF binário, XXE, macro, zip-bomb por
razão de compressão e caminho fora do pacote.

## Limites nomeados

- Arquivo real de cliente, conversão de DWG executada e OCR seguem fora
  deste aceite: conversão é processo separado e isolado (VTX-147) e OCR é
  decisão própria, com ferramenta e licença registradas antes.
- Extração de PDF cobre texto gravado nos fluxos; ordem de leitura de
  layout complexo, tabela vetorial e assinatura digital não são
  prometidas. DOCX não promete estilo, numeração nem revisão controlada;
  XLSX não promete formatação, gráfico nem recálculo.
- O teto de 25 MiB é do extrator em memória; arquivo maior segue o fluxo
  de armazenamento de arquivos grandes (VTX-154) antes de qualquer
  extração, nunca um aumento silencioso de limite.

## Checklist

- [x] Matriz formato × ferramenta × licença com decisão por formato.
- [x] DWG somente como anexo; conversão só em processo separado.
- [x] DXF, PDF, DOCX e XLSX extraídos só com a biblioteca padrão.
- [x] Limites fail-closed contra zip-bomb, XXE, macro e caminho externo.
- [x] Exemplo de extração exercitado com arquivos sintéticos em teste.
- [x] Nenhuma dependência nova, conta, custo ou arquivo real envolvido.

## Fontes

- Backlog mestre VTX-153 e lacuna registrada em
  `docs/lacunas-vtx.md` no repositório privado `SamAlencar/plataforma-projetos`.
- Sandbox de código gerado por IA (VTX-147):
  [sandbox local](../seguranca/sandbox-codigo-ia.md).
- Armazenamento de arquivos grandes (VTX-154):
  [armazenamento](../../docs/operacao/armazenamento-arquivos-grandes.md).
