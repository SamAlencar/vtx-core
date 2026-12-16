# Evidência — VTX-273 supply chain (2026-12-16)

Decisão A2-2026-004: Samuel aprovou em 2026-12-16 14:30 a recomendação
conservadora da proposta do PR #529 — allowlist SPDX só com licenças
permissivas conhecidas, NOTICE gerado e registrado e imagem do scanner
fixada por digest imutável, sem custo novo e reversível por PR.

## Aceite e evidência

| Aceite | Evidência |
| --- | --- |
| Inventário de lockfiles, pins e transitivas | 6 `package-lock.json` + `uv.lock`; gate contou 1703 pacotes nos lockfiles (67 diretos, 1636 transitivos) em 2026-12-16 |
| SBOM | OSV-Scanner gera CycloneDX 1.6 (`--all-packages`), publicado como artefato por 30 dias; SBOM real da main `976a8bef` tinha 1027 componentes e nenhuma licença — por isso a fonte de licença é o lockfile, não o SBOM |
| Licenças | `scripts/validar_licencas_supply_chain.py` fail-closed: npm pelo campo `license` do lockfile, Python pelo inventário curado `knowledge/seguranca/licencas-python.json` (metadados PyPI da versão exata, conferidos em 2026-12-16) validado contra o `uv.lock`; pacote novo sem inventário ou fora da allowlist bloqueia |
| NOTICE | `NOTICE` na raiz gerado dos lockfiles pelo mesmo script; o CI regenera e falha se estiver desatualizado; cópia também vai no artefato |
| Scanner por digest | imagem oficial `ghcr.io/google/osv-scanner-action` v2.7.1 pelo digest do índice multi-arch `sha256:3fa25659351c9a5527b30d73b6f3c2ee0bcac106d6220948211d87379d08f243`, conferido no registry GHCR contra a tag `v2.7.1` em 2026-12-16 (amd64 + arm64 + atestações); a Action anterior referenciava a tag mutável no `action.yml` do commit pinado |
| PR mostra licença, vulnerabilidades e impacto transitivo | resumo do gate no step summary e no artefato (`supply-chain-resumo.md`): contagem por licença, diretas x transitivas, componentes do SBOM e exceções em uso; vulnerabilidade faz o job falhar |
| Incompatível bloqueia ou exige A2 | teste `test_npm_gpl_sem_excecao_falha` demonstra o bloqueio; exceção só nominal, vinculada a decisão A2, em `knowledge/seguranca/politica-licencas.json` |

## Exceções pré-existentes

O inventário real já tinha dependências fora da allowlist permissiva:
MPL-2.0 (web-ifc, axe-core, lightningcss e binários, certifi, pathspec),
LGPL-3.0-or-later (binários sharp/libvips, ifcopenshell, ifctester) e
classificadores GPL sem expressão SPDX (bcf-client, odfpy). São 34
exceções nominais vinculadas à A2-2026-004, com revisão em 2027-03-16.
Nenhuma licença foi presumida: onde o PyPI só publica classificador, o
registro diz isso. Pacote novo com essas licenças bloqueia; exceção nova
exige A2 novo registrado.

## Limites nomeados

- Cobertura é o `vtx-core`; repositório de cliente entra quando houver
  inventário real e autorizado, sem varredura por suposição.
- NOTICE lista pacote, versão e licença a partir dos lockfiles; não
  reproduz o texto integral de cada licença nem copyright de terceiros
  que o lockfile não carrega.
- Atualizar o digest é tarefa própria: conferir a nova tag no registry,
  registrar o digest novo e deixar o CI provar o scanner na HEAD exata.
- Dependabot (VTX-259) e varredura de segredos (VTX-252) não são
  duplicados aqui.

Conclusão sujeita a CI verde e veredito independente na HEAD final exata;
produtor não mescla nem revisa o próprio PR.
