# Receita de domínio — IFC/BIM (VTX-274)

> Decisão: **IfcOpenShell adotado com restrições** (Python, leitura e
> quantitativos), **web-ifc adotado com restrições** (parse no navegador) e
> **That Open Components adotado com restrições** (visualizador). Revisado
> em 2026-12-16; **próxima revisão: 2027-03-16**. Registro:
> [`../recursos.yaml`](../recursos.yaml) (ids `ifcopenshell`, `web-ifc`,
> `thatopen-components`). Estar no catálogo não autoriza entrar em cliente:
> modelo de cliente só em piloto isolado, com arquivo autorizado.

## Candidatos oficiais avaliados (API do GitHub, 2026-12-16)

| Candidato | Licença | Pin em uso | Manutenção (último push) | Decisão |
|---|---|---|---|---|
| [IfcOpenShell/IfcOpenShell](https://github.com/IfcOpenShell/IfcOpenShell) | LGPL-3.0 | `ifcopenshell 0.9.0.post1`, `ifctester 0.9.0` | 2026-12-16 | adotado com restrições |
| [ThatOpen/engine_web-ifc](https://github.com/ThatOpen/engine_web-ifc) | MPL-2.0 | `web-ifc 0.0.78` | 2026-12-15 | adotado com restrições |
| [ThatOpen/engine_components](https://github.com/ThatOpen/engine_components) | MIT | `@thatopen/components 3.6.1`, `@thatopen/fragments 3.6.0` | 2026-12-08 | adotado com restrições |

Restrição de licença: IfcOpenShell é LGPL-3.0 e web-ifc é MPL-2.0 — uso por
import/dependência sem copiar nem modificar o código upstream; qualquer
modificação, redistribuição ou empacotamento em produto de cliente exige
revisão das obrigações da licença antes (e A2 se houver dúvida). Os pins
acima são os das skills locais (`.cursor/skills/ifc-python/ORIGEM.md`,
`.cursor/skills/ifc-web/package.json`); atualizar pin exige diff revisado
e a suíte IFC verde.

## Receita (uso permitido)

1. Python: skill `.cursor/skills/ifc-python/` e pacote `core/vtx_ifc/`
   (objetos, quantitativos, receitas, IDS) sobre o IfcOpenShell pinado;
   fixtures sintéticas geradas pela própria skill, sem modelo de cliente.
2. Web: skill `.cursor/skills/ifc-web/` com web-ifc + That Open pinados no
   `package-lock.json` da skill; assets WASM preparados pelo script da
   skill, sem CDN nem envio do modelo a terceiros.
3. Validação: `ifctester`/IDS (`core/vtx_ifc/exemplo.ids`) e a suíte
   `tests/test_ifc_*.py`, `tests/test_objetos_ifc.py`,
   `tests/test_vtx_ifc_pacote.py` como evidência mínima de qualquer troca
   de pin.
4. Piloto isolado antes de cliente: arquivo IFC autorizado, medição de
   objetos/quantitativos conferida contra o modelo, limites nomeados
   (schema IFC2x3 × IFC4, tamanho, desempenho no navegador).

## Segurança

Modelo IFC de cliente é dado do cliente: não subir para serviço externo,
não commitar no repo, não usar em fixture pública. Parse de arquivo não
confiável roda isolado (processo/navegador sem credencial). A evidência
aqui é metadados oficiais + skills/pacote/testes já na main — nenhuma
execução nova do upstream foi feita nesta tarefa.
