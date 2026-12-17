---
name: verificacao-rapida
description: Use antes de commit ou PR para rodar verificações rápidas proporcionais aos arquivos alterados e obter evidência fresca, sem substituir a CI nem a revisão independente.
---

# Verificação rápida

## Quando usar

Depois de implementar e antes de afirmar que algo está pronto,
commitar ou abrir PR. Inclui commits, staged, unstaged e untracked.

## Comando (na raiz do repositório)

```bash
python scripts/verificar.py --base main
```

## Como ler a saída

- Somente leitura: não instala dependências. Ferramenta ausente é
  achado declarado, nunca aprovação presumida.
- Falha em qualquer verificação: corrija a causa e rode de novo;
  não contorne com flag de pular teste nem edite o verificador para
  passar.
- Sucesso aqui é evidência local proporcional ao diff. A entrega só
  fecha com a suíte relevante, CI verde e revisão independente na
  HEAD exata do PR.

## Limites

- Não prova comportamento fora dos arquivos alterados nem substitui
  o checklist de revisão da VTX-078 quando ele existir.
- Quem produziu não usa esta receita para aprovar o próprio PR.
