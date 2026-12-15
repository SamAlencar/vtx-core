# VTX-300 — retificação de proveniência (lote 37)

Data: 15/12/2026  
Base de verificação: `8464e543536670923048fbd26ed8bbf819211dcf` (main após o merge do PR #404)

## Escopo e método

Este incremento trata exclusivamente da divergência identificada no lote 35 para `knowledge/ferramentas/versoes-pinadas.md`. O histórico do arquivo foi conferido pelos commits e respectivos diffs:

| Commit | Evidência no histórico |
|---|---|
| `02162b3412a1508e1310c2cb5e8530868ba3b578` | Adiciona `knowledge/ferramentas/versoes-pinadas.md`. |
| `ae6adbd0df4e6fbe4a8c033148142e89b909c4e2` | Altera o documento, ampliando a baseline e as fontes oficiais. |
| `8341b608f2390a29ab87ba3d90ce34b7979391b5` | Altera o documento, atualizando a seção Python e a referência ao `uv.lock`. |

O SHA `f897301d8b47afdb590a838c7e976735df1e7a58`, anteriormente registrado no catálogo, corresponde a alterações da VTX-303 e não altera o documento de versões pinadas.

## Resultado

- Referência de proveniência do catálogo corrigida para os três commits que efetivamente alteraram o documento.
- Conteúdo de `knowledge/ferramentas/versoes-pinadas.md` preservado.
- `curadoria: pendente` preservado; não há evidência conjunta de proprietário documental, aceite de maturidade e revisão formal datada.
- Contagem inalterada: **110 registros; 104 pendentes; 6 completos; 0 sem registro**.
- Teste contratual adicionado para impedir a regressão da referência incorreta e conferir os três SHAs documentados.

## Limites e governança

A correção comprova somente proveniência histórica. Não promove maturidade, não atribui proprietário nem data de revisão e não altera a baseline técnica. Sem A2, custo, contas, credenciais, segredos, dados pessoais, permissões, deploy ou publicação. ROADMAP não editado manualmente; paridade cabe ao gerador oficial. VTX-010 permanece parcial e fora do escopo.

Testes locais não executados nesta sessão via API; exigir CI integral verde e revisão independente na HEAD exata.

Produtor não mescla.
