# VTX-272 — checkpoint operacional e retomada

Data: 2026-12-15
Base inicial do produtor: `fd75024b0bf2c4250728242692d148caffd82864`; revisão sincronizada com a main `3dfdbd5e4a061829bd65aa9cd68bdca5e06cd10a`.

## Aceite e evidência

Aceite do mestre (`backlog/projeto.yaml`, VTX-272): projeto gerado recebe os modelos novos, observação vencida ou sem data é sinalizada e o checkpoint permite retomar sem reler a conversa.

- **Modelos novos no projeto gerado:** `scripts/bootstrap_projeto.sh` materializa `knowledge/templates/memoria-projeto/` em `docs/memoria/` com responsável e datas concretos. O teste de bootstrap em `tests/test_validar_memoria.py` assere que o `contexto-ativo.md` gerado traz `Estado: inativo`, `Próximo passo exato` e `Não repetir`, e que `validar_checkpoint` o aceita.
- **Observação vencida ou sem data sinalizada:** `scripts/validar_memoria.py` rejeita metadado vencido, data inválida/futura e placeholder de data fora dos modelos; observações sem data são sinalizadas por `validar`. Coberto pelos testes existentes de frescor.
- **Checkpoint e retomada:** o modelo `contexto-ativo.md` define o contrato de handoff (estado, tarefa, objetivo, feito com evidência, próximo passo exato, não repetir, bloqueios e data). `validar_memoria.py --checkpoint` é fail-closed: exige exatamente um `Estado`, rejeita campos ausentes, duplicados, vazios ou placeholders e `Atualizado em` inválido ou futuro em checkpoint ativo, e imprime o próximo passo exato na retomada.

## Retomada real entre agentes (2026-12-15)

Além do teste sintético em processo independente, a retomada foi demonstrada em uso real nesta revisão: o revisor gravou um checkpoint ativo da própria revisão do PR 488 (tarefa, objetivo, feito com evidência apontando HEAD sincronizada `170efd426f6ee36c12c503cbfb349bc285e1aab2` e base `3dfdbd5e`, próximo passo exato de conferência, não repetir e bloqueios) e um agente independente, recebendo somente o caminho do checkpoint, validou o arquivo (`checkpoint ok`, próximo passo impresso), executou a conferência registrada e reportou HEAD, base e CI conferindo exatamente com o checkpoint, sem nenhuma escrita e sem reler a conversa do revisor. Ao encerrar o incremento, o checkpoint foi compactado: `Estado: inativo`, detalhe operacional removido, validador aceitando com "Checkpoint inativo; não há retomada pendente."

## Verificação

- Local (revisor): `python3 -m unittest tests.test_validar_memoria` — 12 testes, OK, incluindo rejeição de Estado duplicado e de data futura e o modelo novo no bootstrap. Ruff local indisponível nesta máquina; coberto pelo check `lint-python` do CI.
- CI integral verde e veredito independente na HEAD final exata são exigidos antes do merge sequencial da coordenação; o produtor não mescla.
- VTX-272 registrada como concluída no diário `backlog/2026-12-15.yaml`, com ROADMAP regenerado somente pelo gerador oficial.

## Restrições

Sem hooks, workers, serviços hospedados, credenciais, segredos, dados pessoais, custo novo, publicação ou deploy. Nenhuma A2 foi exercida.
