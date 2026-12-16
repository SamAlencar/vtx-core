# VTX-301 — perfil cliente nos quatro esqueletos

Data: 15/12/2026

## Lacuna observada após o PR #376

O validador exigia corretamente `docs/suporte.md` para `tipo_projeto: cliente`, mas os esqueletos `api`, `site` e `web-next` não continham esse documento. Assim, a regra negativa era coberta, porém o fluxo positivo de cliente não podia ser materializado nesses três tipos.

## Incremento

- Adicionado `docs/suporte.md` aos esqueletos api, site e web-next.
- Cada documento começa como não aplicável para o perfil interno, com justificativa objetiva, responsável, evidência e gate.
- O documento orienta a registrar canal, horário, escopo e SLA sem inventar compromisso contratual nem incluir dados pessoais ou credenciais.
- Inventário explícito atualizado; versões api/site/web-next elevadas para 1.2.0/1.2.0/1.3.0, com changelogs e migração manual opt-in.
- Teste de integração gera os quatro esqueletos, promove o perfil para cliente/alto/operação, torna aplicáveis os contratos condicionais e exige validação sem erros.

## Checklist e evidência

- [x] Inspecionada a ausência de suporte nos diretórios api/site/web-next na base.
- [x] Criado documento de suporte com contrato inicial não aplicável e justificativa.
- [x] Atualizado `templates/INVENTARIO.json` e versões/changelogs individuais.
- [x] Adicionado teste positivo de perfil cliente/alto/operação nos quatro esqueletos.
- [x] Diário atualizado; VTX-301 permanece parcial.
- [x] ROADMAP não editado manualmente; status efetivo não muda.
- [ ] Ruff e unittest locais — não executados: esta sessão não dispõe de checkout local.
- [ ] CI integral verde na HEAD exata.
- [ ] Revisão independente na HEAD exata.

## Limites

Sem alteração do validador, bootstrap ou projetos já gerados. Sem alteração em catálogo/VTX-300, F13, VTX-302, credenciais, segredos, dados pessoais, A2, custo, deploy, publicação ou configuração administrativa. Produtor não mescla.
