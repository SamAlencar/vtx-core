# Receita de domínio — Diagramas (VTX-274)

> Decisão: **diagramas editoriais adotado** (skill VTX adaptada do
> diagram-design, HTML+SVG autocontido) para ADR, arquitetura e fluxos
> publicados; **Mermaid segue em avaliação** (id `mermaid`, curadoria
> VTX-266) só como rascunho em Markdown, sem promoção nesta tarefa.
> Revisado em 2026-12-16; **próxima revisão: 2027-03-16** (a do registro
> adotado é 2027-03-13). Registro: [`../recursos.yaml`](../recursos.yaml)
> (ids `diagramas-editoriais`, `mermaid`). Estar no catálogo não autoriza
> publicar diagrama de cliente sem revisão do conteúdo.

## Candidatos oficiais avaliados (API do GitHub, 2026-12-16)

| Candidato | Licença | Pin | Manutenção (último push) | Decisão |
|---|---|---|---|---|
| [cathrynlavery/diagram-design](https://github.com/cathrynlavery/diagram-design) | MIT | `7a12007` (adaptação VTX-141) | 2026-12-16 | adotado (adaptação local) |
| [mermaid-js/mermaid](https://github.com/mermaid-js/mermaid) | MIT | sem pin validado | 2026-12-16 | em avaliação (não promover) |

## Receita (uso permitido)

1. Diagrama que vai para ADR/docs/site: skill `.cursor/skills/diagramas/`
   (arquitetura, fluxograma, sequência), tema VTX local, fontes do sistema,
   sem Google Fonts, sem script do repositório de origem e sem servidor.
   Atribuição e pin em `.cursor/skills/diagramas/NOTICE.md`.
2. Exportar PNG, se precisar, com o Playwright já adotado — não instalar
   ferramenta nova só para exportar.
3. Rascunho rápido em Markdown pode usar bloco Mermaid quando o destino já
   renderiza, sabendo que ele segue em avaliação: nada de depender dele em
   template de cliente até curadoria com pin e piloto.
4. Diagrama é documento: revisar rótulos, dados e segredos antes de
   publicar; diagrama de arquitetura de cliente não expõe credencial,
   endereço interno nem dado pessoal.

## Segurança

HTML autocontido sem rede; não executar scripts do upstream; conteúdo do
diagrama passa pela mesma revisão de qualquer documento público. A
evidência é a adaptação local com NOTICE/pin + diagramas de ADR já
publicados no med-hub; o upstream não foi reexecutado nesta tarefa.
