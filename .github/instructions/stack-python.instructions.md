---
name: "stack-python"
description: "Python (adaptado do ECC ao padrão VTX) — VTX-138 — espelho Copilot VTX-238"
applyTo: "**/*.py,**/*.pyi"
---

# Python

Estende `.github/instructions/stack-comum.instructions.md`.

- PEP 8 aplicada pelo `ruff format` e pelo `ruff check`; não formate à mão nem acrescente outro formatador.
- Anotação de tipo em toda assinatura pública; `mypy` nos módulos de regra.
- Dado sem comportamento em `@dataclass(frozen=True)` ou `NamedTuple`; DTO de entrada validado na borda.
- Dependência por `typing.Protocol` (ex.: um repositório com `buscar` e `salvar`), para testar sem banco falso pesado.
- Recurso (arquivo, conexão) sempre com `with`; iteração grande com gerador.
- Exceção específica (`ValueError`, erro do domínio), nunca `except:` nu; mensagem sem segredo.
- `pathlib` para caminhos; `subprocess` com lista de argumentos e `check`, nunca `shell=True` com entrada externa.
- Teste com `unittest` (padrão do vtx-core) ou `pytest` quando o projeto já usa.
