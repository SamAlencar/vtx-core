# VTX-272 — checkpoint operacional e retomada

Data: 2026-12-15  
Base: `fd75024b0bf2c4250728242692d148caffd82864`

## Escopo entregue nesta etapa

- O modelo `contexto-ativo.md` agora define o contrato de handoff: estado, tarefa, objetivo, feito com evidência, próximo passo exato, itens que não devem ser repetidos, bloqueios e data.
- A documentação exige que a retomada seja possível pelo checkpoint e pelas evidências referenciadas, sem depender da conversa anterior.
- `scripts/validar_memoria.py --checkpoint` valida checkpoints ativos e rejeita campos ausentes, duplicados, vazios ou placeholders; checkpoints inativos não exigem conteúdo operacional.
- O teste de integração gera um projeto pelo bootstrap, preenche um checkpoint de demonstração e invoca o validador em um processo Python separado, simulando a transferência entre sessões/agentes.

## Limite da evidência

O teste automatizado demonstra que o artefato gerado contém informação suficiente para passar pelo contrato de handoff em um processo independente. O cenário é sintético: não comprova ainda uma retomada em tarefa real por outro agente nem a limpeza de um incremento real encerrado. Não registrar esse teste como evidência de uso real.

## Verificação

- Testes adicionados em `tests/test_validar_memoria.py` para checkpoint completo, incompleto e retomada em processo independente.
- A execução local não foi realizada nesta etapa. Exigir CI integral verde e revisão independente na HEAD exata do PR.
- A VTX-272 permanece em andamento até demonstração operacional real da retomada e da compactação/limpeza.

## Restrições

Sem hooks, workers, serviços hospedados, credenciais, segredos, dados pessoais, custo novo, publicação ou deploy. Nenhuma A2 foi exercida. O produtor não mescla.
