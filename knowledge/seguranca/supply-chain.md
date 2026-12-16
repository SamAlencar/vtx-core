# Supply chain de dependências

Dependência é código de terceiro rodando com o nosso nome. Esta página é o portão.

## Antes de adotar

- Protocolo search-first cumprido, com licença, pin e riscos registrados no catálogo.
- Origem oficial conferida; nome parecido com projeto famoso é sinal de alerta.
- Scripts de instalação lidos; instalador opaco não roda.
- Telemetria desligada ou recurso fora.

## No projeto

- Versão pinada e lockfile commitado; upgrade em tarefa própria com teste.
- SBOM CycloneDX gerado no CI pelo OSV-Scanner em imagem fixada por digest imutável (nunca tag), publicado como artefato; vulnerabilidade faz o job falhar.
- Licença só entra se estiver na allowlist SPDX permissiva de `politica-licencas.json` (A2-2026-004); desconhecida, ausente ou fora da lista bloqueia o CI, salvo exceção nominal vinculada a decisão A2. Pacote Python novo exige inventário em `licencas-python.json` conferido contra o `uv.lock`.
- Arquivo NOTICE na raiz gerado dos lockfiles por `scripts/validar_licencas_supply_chain.py`; o CI falha se estiver desatualizado. O resumo do gate (licenças, diretas x transitivas, exceções) vai ao step summary e ao artefato do SBOM.

## Na manutenção

- Revisão periódica do catálogo: manutenção, licença e vulnerabilidade nova.
- Recurso abandonado ou com licença mudada sai do adotado e ganha substituto registrado.
- Remoção planejada desde a adoção: quem sabe tirar, pode adotar.

## Classificação

Uso adotado e pinado é A0. Biblioteca nova reversível é A1 com registro. Custo, licença restritiva, credencial ou escrita externa é A2. Copiar sem licença e executar código opaco é A3.
