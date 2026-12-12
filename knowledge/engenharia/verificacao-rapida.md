# Verificação rápida por área

Antes do PR, rode o menor conjunto que prova a mudança.

| Área | Verificação |
|---|---|
| Backlog | `python scripts/validar_backlog.py` |
| Documentação | `python scripts/verificar_links.py` |
| Python | `python -m unittest discover tests` |
| Catálogo | `python scripts/validar_catalogo.py` |
| Contexto do agente | `python scripts/pacote_contexto.py <id>` |
| Ambiente | `python scripts/doctor.py` |

CI verde continua obrigatório; verificação rápida é para falhar cedo e barato.
