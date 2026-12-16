---
name: ifc-quantitativos
description: Use ao gerar quantitativos (planilha XLSX) e rascunho de memorial descritivo a partir de um modelo IFC, extraindo as quantidades declaradas IfcElementQuantity por elemento, com totais, avisos e revisão do projetista.
---

# Quantitativos e memorial a partir do IFC (VTX-159)

O código vive em `vtx_ifc.quantitativos` (`core/vtx_ifc/quantitativos.py`, só biblioteca padrão, somente leitura; testes em `tests/test_ifc_quantitativos.py` com modelo de exemplo sintético). Leitura/edição do modelo e IDS: skill `ifc-python`. Domínio BIM/IFC: `projects/plataforma-projetos/conhecimento/bim-ifc.md`.

## Uso

```bash
python -m vtx_ifc.quantitativos modelo.ifc --xlsx quantitativos.xlsx --memorial memorial.md
```

Ou pela API: `extrair(texto_ifc)` devolve linhas por elemento, totais por quantidade/unidade, elementos sem quantidades e avisos; `gerar_xlsx(resultado, destino)` e `gerar_memorial(resultado)` produzem os dois entregáveis.

## O que a extração faz

- Lê os conjuntos `IfcElementQuantity` (`Qto_*`) ligados ao elemento por `IfcRelDefinesByProperties` e os herdados do tipo por `IfcRelDefinesByType`, marcando a origem de cada linha; se o elemento declara a mesma quantidade que o tipo, a do elemento prevalece e a do tipo sai como aviso, sem duplicar o total.
- Aceita `IfcQuantityLength`, `IfcQuantityArea`, `IfcQuantityVolume`, `IfcQuantityCount`, `IfcQuantityWeight` e `IfcQuantityTime`, com a unidade declarada na quantidade (SI com prefixo, conversão ou derivada). Sem unidade declarada, a linha diz `(tipo, unidade do projeto)` para conferência — nunca presume metro.
- Planilha XLSX com aba de detalhe (GlobalId, classe, elemento, conjunto, quantidade, tipo, valor, unidade, origem) e aba de totais por quantidade e unidade.
- Memorial em Markdown como **rascunho**: totais, quantidades por elemento, elementos sem quantidades, avisos e checklist de revisão do projetista.

## Regras para agentes

1. Somente leitura: nunca grave por cima do modelo nem altere quantidades para "fechar" o relatório.
2. Nunca invente nem estime quantidade ausente (nem a partir da geometria): elemento sem `IfcElementQuantity` aparece na lista de faltantes para o projetista completar no modelo ou justificar.
3. Erro é erro: referência quebrada, valor negativo/não numérico e quantidade duplicada no elemento interrompem a extração com mensagem nomeada; não contorne descartando linhas.
4. Conjunto de quantidades sem elemento ligado é aviso explícito no memorial, não descarte silencioso.
5. Confira a unidade de cada total contra o projeto antes de apresentar números; totais só somam a mesma quantidade na mesma unidade.
6. O memorial é rascunho para revisão do projetista: sem texto de norma, sem assinatura e sem responsabilidade técnica da IA; descrições, materiais e acabamentos são completados pelo projetista.

## Checklist

- [x] Extração, totais, XLSX e memorial exercitados em teste com modelo de exemplo sintético (paredes, laje, porta sem quantidades, conjunto órfão).
- [x] Recusas fail-closed testadas: valor negativo, referência quebrada, duplicidade e arquivo que não é IFC.
- [ ] Modelo real de cliente conferido pelo projetista (fora deste incremento; nenhum arquivo de cliente foi usado).
- [ ] Memorial revisado e assinado pelo responsável técnico do projeto concreto.
