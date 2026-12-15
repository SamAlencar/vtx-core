# VTX-300 — reconciliação da fila de curadoria (lote 36)

Data: 15/12/2026  
Base de verificação: `9ee8f1cd359436866a3103047a9b721063779532` (main após merge do PR #398, lote 35)

## Escopo e método

A reconciliação confrontou os 104 registros com `curadoria: pendente` em `knowledge/catalogo.yaml` com as evidências individuais dos lotes 25–35 e as exclusões de escopo já estabelecidas. A matriz completa está em [vtx-300-lote-36-matriz-cobertura-curadoria-2026-12-15.csv](vtx-300-lote-36-matriz-cobertura-curadoria-2026-12-15.csv), com uma linha por registro pendente, referência documental e justificativa.

O teste contratual valida que a matriz cobre exatamente o conjunto pendente do catálogo, sem duplicidades; para cada auditoria anterior, exige que o relatório referenciado identifique o caminho do documento na seção de registros verificados (caminho completo ou sufixo inequívoco) e restringe as referências aos relatórios dos lotes 25–35. Também fixa os seis caminhos excluídos e confere os marcadores específicos de cada justificativa, além das contagens 97/1/6. A matriz não transforma proveniência em maturidade, não promove curadoria e não altera o catálogo.

## Resultado reproduzível

- Registros pendentes reconciliados na matriz: **104/104**.
- Cobertos por auditoria individual anterior (lotes 25–35): **97**.
- Novo registro elegível sem auditoria anterior identificado: **1** — `knowledge/seguranca/rotacao-de-segredos.md`.
- Excluídos por escopo explícito: **6** — F13/IFC e competências especializadas (3), pilotos Graphify/Trail-Code (2) e F11 (1).
- Registros promovidos para curadoria completa: **0**.
- Alterações em `knowledge/catalogo.yaml`: **nenhuma**.
- Contagem preservada: **110 registros; 104 pendentes; 6 completos; 0 sem registro**.

### Auditoria individual do registro novo

`knowledge/seguranca/rotacao-de-segredos.md` contém um procedimento de cinco etapas: gerar o segredo sem expô-lo; atualizar os locais indicados; executar o teste pertinente e registrar evidência; revogar o segredo anterior e confirmar que não autentica; registrar o evento sem o valor secreto. O texto também determina revogação prioritária diante de suspeita de vazamento e classifica rotação de produção como A2.

A inspeção confirma que o documento é um procedimento conciso e de uso operacional, mas não apresenta proprietário documental, registro de uma rotação efetivamente executada, evidência de revogação/teste nem revisão formal datada no catálogo. Portanto, permanece em `curadoria: pendente`. Nenhum segredo, conta ou serviço foi acessado; nenhuma rotação foi executada.

### Exclusões preservadas

As seis exclusões estão individualizadas na matriz e não são tratadas como auditorias concluídas: versionamento IFC e funções de domínio da frente F13/plataforma-projetos; competências especializadas ligadas à mesma frente; pilotos Graphify e Trail-Code; e plataforma interna F11. As justificativas são de enquadramento de escopo, não de maturidade.

## Limites e governança

Nenhum registro foi promovido e nenhum conteúdo-fonte ou metadado do catálogo foi alterado. Sem A2 nova, custo, contas, credenciais, segredos, dados pessoais, permissões, deploy ou publicação. ROADMAP não editado manualmente; paridade cabe ao gerador oficial. VTX-010 permanece parcial e fora do escopo.

A VTX-300 permanece parcial: 97 registros têm auditoria individual anterior referenciada, um novo registro foi auditado neste lote e seis estão explicitamente fora do escopo. A matriz não declara a conclusão da VTX-300 nem converte inventário/proveniência em curadoria completa.

Testes locais não foram executados nesta sessão via API; exigir CI integral verde e revisão independente na HEAD exata.

Produtor não mescla.
