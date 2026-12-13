# Versionamento dos templates

## Escopo e fonte de verdade

`templates/VERSION` é a versão SemVer do conjunto de arquivos compartilhados que o sincronizador gerencia (`GERIDOS` em `scripts/sincronizar_regras.py`). O valor é copiado para `.vtx/template-version` no repositório gerado e é comparado na verificação de defasagem.

O marcador identifica a versão do pacote compartilhado gerido pelo sincronizador; não afirma que todos os arquivos específicos de `templates/api`, `templates/site`, `templates/web-next` e `templates/projeto` sejam sincronizados em clientes existentes. Esses esqueletos são copiados no bootstrap. Mudanças neles devem indicar no changelog os tipos afetados e a migração manual necessária, sem atualização silenciosa.

## Regra de versão

Usar SemVer `MAJOR.MINOR.PATCH`:

- **PATCH:** correção ou ajuste compatível, sem exigir alteração de uso no cliente.
- **MINOR:** novo arquivo/regra ou capacidade compatível, sem remover contrato existente.
- **MAJOR:** remoção, renomeação, mudança incompatível ou migração manual obrigatória.

Toda mudança publicada no conjunto gerido incrementa `templates/VERSION` e recebe entrada no `templates/CHANGELOG.md`, no mesmo PR. A entrada registra data, versão, motivo, arquivos ou tipos afetados, impacto em clientes existentes e ação necessária. Não reutilizar versões nem editar histórico para simular aplicação retroativa.

## Aplicação e verificação

- O bootstrap aplica o conjunto compartilhado e grava a versão em `.vtx/template-version`.
- `python scripts/sincronizar_regras.py <repo>` atualiza explicitamente os arquivos geridos e informa a versão aplicada.
- `python scripts/sincronizar_regras.py --verificar <repo>` é somente leitura e retorna código 1 quando conteúdo ou marcador divergir.
- `python scripts/sincronizar_regras.py --verificar-lote <manifesto>` verifica vários clientes sem escrever neles e informa a versão esperada.

A versão do marcador só muda quando a sincronização explícita aplica o arquivo `.vtx/template-version`. Nenhum cliente é atualizado por causa de um commit no vtx-core. Revisar diferenças locais antes de sincronizar: arquivos geridos divergentes serão substituídos pela fonte VTX quando o operador executar a sincronização.

## Checklist de release

- [ ] Identificar se a mudança pertence ao conjunto compartilhado ou a um esqueleto específico.
- [ ] Avaliar compatibilidade e escolher o bump SemVer.
- [ ] Atualizar `templates/VERSION` e `templates/CHANGELOG.md` no mesmo PR.
- [ ] Descrever impacto e migração para clientes existentes.
- [ ] Testar bootstrap, sincronização explícita, verificação e lote.
- [ ] Confirmar que nenhum fluxo atualiza clientes silenciosamente.
