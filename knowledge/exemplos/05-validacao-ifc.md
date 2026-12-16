# Golden path 5 — Validação IFC

> VTX-268 · Padrão 5 de 5 · Autocontido: leia só este arquivo para adaptar.

## Entrada

Pedido típico: "conferir o modelo IFC antes de aceitar/publicar".
Pré-condições: arquivo tratado como não confiável, validação em
camadas e nenhum aceite por "abriu no visualizador". Saída esperada:
relatório por camada (sintaxe, esquema, IDS, identidade) com
aprovado/recusado e motivo acionável, sem alterar o arquivo.

## Arquivos

- `app/validar_ifc.py` — camadas baratas primeiro, fail-closed.
- `requisitos.ids` — especificações IDS do projeto (o que conferir).
- `tests/test_validar_ifc.py` — válido, esquema errado, id duplicado.

## Código mínimo

Comece pelo cabeçalho STEP/SPF e pelo `FILE_SCHEMA` declarado, sem
presumir equivalência entre esquemas; identidade é o `GlobalId`
(22 caracteres do alfabeto IFC), único por elemento. Só depois rode
a validação IDS com a ferramenta pinada do projeto.

```python
import re

GLOBAL_ID = re.compile(r"^[0-9A-Za-z_$]{22}$")
ESQUEMAS_ACEITOS = {"IFC4", "IFC4X3"}


def validar_cabecalho(texto):
    """Camada 1+2: sintaxe STEP e esquema declarado; recusa cedo."""
    if not isinstance(texto, str) or not texto:
        return ["arquivo vazio ou não textual"]
    if "ISO-10303-21;" not in texto[:512]:
        return ["arquivo não é STEP/SPF (cabeçalho ausente)"]
    achado = re.search(r"FILE_SCHEMA\(\('([^']+)'\)\)", texto[:4096])
    if not achado:
        return ["FILE_SCHEMA ausente: esquema não presumível"]
    if achado.group(1).upper() not in ESQUEMAS_ACEITOS:
        return [f"esquema não aceito nesta etapa: {achado.group(1)}"]
    return []


def validar_global_ids(ids):
    """Camada de identidade: formato e unicidade, sem inventar id."""
    if not isinstance(ids, (list, tuple)):
        return ["lista de GlobalId ausente"]
    erros = [f"GlobalId fora do formato: {i!r}" for i in ids
             if not isinstance(i, str) or not GLOBAL_ID.match(i)]
    vistos, duplicados = set(), set()
    for i in ids:
        if not isinstance(i, str):
            continue
        if i in vistos:
            duplicados.add(i)
        vistos.add(i)
    erros += [f"GlobalId duplicado: {i}" for i in sorted(duplicados)]
    return erros
```

Camada IDS: rode a especificação do projeto com ferramenta e versão
pinadas, guarde o relatório (regra, elemento por GlobalId, esperado
× encontrado) e trate ferramenta ausente/erro de execução como
recusa, nunca como aprovação. Geometria e desempenho são camadas
separadas, com limites próprios — não misture os vereditos.

## Testes

- IFC sintético válido nas camadas baratas: sem erros.
- Sem cabeçalho STEP ou sem `FILE_SCHEMA`: recusado com motivo.
- Esquema fora da lista: recusado, sem equivalência inventada.
- GlobalId curto, com caractere inválido ou duplicado: recusado.
- IDS com propriedade obrigatória ausente: relatório aponta regra e
  GlobalId; ferramenta IDS indisponível: recusado (fail-closed).

## Comandos

```bash
python -m pytest tests/test_validar_ifc.py -q
```

## Erros comuns

- Aceitar porque o visualizador abriu: renderizar não é validar.
- Presumir que IFC2X3/IFC4/IFC4x3 são intercambiáveis sem regra.
- Identificar elemento por nome ou posição em vez de GlobalId.
- Relatório que diz "inválido" sem regra, elemento nem esperado.

## Anti-padrões

- Corrigir o arquivo do projetista em silêncio e aceitar o corrigido.
- Gerar GlobalId novo para "consertar" duplicado sem registrar.
- Validar só no navegador e confiar no resultado enviado.

## Adaptação

Troque esquemas aceitos e o arquivo IDS pelos do projeto, mantendo
camadas separadas, fail-closed e relatório por GlobalId. A ferramenta
IDS/IFC concreta entra pinada, com licença conferida, atrás desta
interface. Referência quando precisar aprofundar: conhecimento
BIM/IFC e skills IFC na base; este exemplo basta para começar.
