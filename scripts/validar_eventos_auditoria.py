"""Valida eventos JSONL já sanitizados contra o contrato VTX-293.

O comando é somente leitura e não sanitiza nem torna logs brutos seguros.
"""

from __future__ import annotations

import argparse
import io
import json
import sys
from pathlib import Path
from typing import Any

import jsonschema

RAIZ = Path(__file__).resolve().parents[1]
SCHEMA = RAIZ / "knowledge/seguranca/auditoria-de-acessos.schema.json"
MAX_ARQUIVO_BYTES = 10 * 1024 * 1024
MAX_LINHA_BYTES = 256 * 1024
MAX_DIAGNOSTICOS = 100
MAX_DIGITOS_INTEIRO_JSON = 128


class JSONDuplicadoError(ValueError):
    """Indica chave repetida em objeto JSON."""


class JSONConstanteInvalidaError(ValueError):
    """Indica constante não padronizada aceita pelo parser permissivo."""


class JSONNumeroInvalidoError(ValueError):
    """Indica literal inteiro acima do limite seguro de conversão."""


class JSONUnicodeInvalidoError(ValueError):
    """Indica surrogate UTF-16 isolado em string JSON."""


def _inteiro_json(valor: str) -> int:
    """Converte inteiros JSON somente até o limite explícito de dígitos."""
    if len(valor.lstrip("-")) > MAX_DIGITOS_INTEIRO_JSON:
        raise JSONNumeroInvalidoError
    return int(valor)


def _contem_surrogate(valor: Any) -> bool:
    """Detecta surrogate UTF-16 isolado em qualquer string da estrutura JSON."""
    pendentes = [valor]
    while pendentes:
        atual = pendentes.pop()
        if isinstance(atual, str):
            if any(0xD800 <= ord(caractere) <= 0xDFFF for caractere in atual):
                return True
        elif isinstance(atual, dict):
            for chave, item in atual.items():
                pendentes.extend((chave, item))
        elif isinstance(atual, list):
            pendentes.extend(atual)
    return False


def _objeto_sem_chaves_duplicadas(pares: list[tuple[str, Any]]) -> dict[str, Any]:
    objeto: dict[str, Any] = {}
    for chave, valor in pares:
        if chave in objeto:
            raise JSONDuplicadoError
        objeto[chave] = valor
    return objeto


def _rejeitar_constante_json(valor: str) -> None:
    """Rejeita NaN e infinitos, que não pertencem à sintaxe JSON."""
    raise JSONConstanteInvalidaError


def _caminho_erro(
    erro: jsonschema.ValidationError, campos_conhecidos: set[str]
) -> str:
    """Formata o caminho sem ecoar nomes arbitrários vindos da entrada."""
    partes: list[str] = []
    for parte in erro.absolute_path:
        if isinstance(parte, str):
            partes.append(
                parte if parte in campos_conhecidos else "[campo-nao-reconhecido]"
            )
        else:
            partes.append(str(parte))
    if erro.validator == "additionalProperties":
        partes.append("[campo-nao-reconhecido]")
    return "$" if not partes else "$." + ".".join(partes)


def validar_arquivo(caminho: Path, schema_path: Path = SCHEMA) -> tuple[int, list[str]]:
    """Valida JSONL limitado em tamanho sem incluir valores dos eventos nos erros."""
    try:
        with caminho.open("rb") as arquivo:
            conteudo = arquivo.read(MAX_ARQUIVO_BYTES + 1)
        if len(conteudo) > MAX_ARQUIVO_BYTES:
            return 0, ["arquivo excede o limite de tamanho permitido"]
        texto = conteudo.decode("utf-8")
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        jsonschema.Draft202012Validator.check_schema(schema)
        validador = jsonschema.Draft202012Validator(
            schema, format_checker=jsonschema.FormatChecker()
        )
        campos_conhecidos = set(schema.get("properties", {}))
        # JSONL delimita registros por LF (com CR opcional antes dele).
        # StringIO itera por LF sem materializar uma lista de todas as linhas;
        # U+0085/U+2028/U+2029 dentro de strings JSON permanecem intactos.
        linhas = io.StringIO(texto)
    except (OSError, UnicodeError, json.JSONDecodeError, jsonschema.SchemaError):
        return 0, ["não foi possível ler o arquivo ou o schema"]

    quantidade = 0
    erros: list[str] = []
    truncado = False

    def registrar_erro(diagnostico: str) -> bool:
        """Registra até o teto; retorna False ao encontrar o diagnóstico excedente."""
        nonlocal truncado
        if len(erros) >= MAX_DIAGNOSTICOS:
            erros.append(
                f"demais diagnósticos omitidos após {MAX_DIAGNOSTICOS} ocorrências"
            )
            truncado = True
            return False
        erros.append(diagnostico)
        return True

    for numero, linha_original in enumerate(linhas, start=1):
        linha = linha_original.removesuffix("\r")
        if len(linha.encode("utf-8")) > MAX_LINHA_BYTES:
            if not registrar_erro(
                f"linha {numero}: excede o limite de tamanho permitido"
            ):
                break
            continue
        if not linha.strip():
            continue
        try:
            evento = json.loads(
                linha,
                object_pairs_hook=_objeto_sem_chaves_duplicadas,
                parse_constant=_rejeitar_constante_json,
                parse_int=_inteiro_json,
            )
            if _contem_surrogate(evento):
                raise JSONUnicodeInvalidoError
        except RecursionError:
            if not registrar_erro(
                f"linha {numero}: JSON excede a profundidade de processamento"
            ):
                break
            continue
        except (
            json.JSONDecodeError,
            JSONDuplicadoError,
            JSONConstanteInvalidaError,
            JSONNumeroInvalidoError,
            JSONUnicodeInvalidoError,
        ):
            if not registrar_erro(
                f"linha {numero}: JSON inválido ou com chave duplicada"
            ):
                break
            continue

        quantidade += 1
        if not isinstance(evento, dict):
            if not registrar_erro(f"linha {numero}: $ deve ser um objeto JSON"):
                break
            continue

        try:
            # iter_errors é consumido sob demanda: não materializar nem ordenar
            # toda a coleção, pois uma única linha pode gerar muitos erros.
            for erro in validador.iter_errors(evento):
                caminho_erro = _caminho_erro(erro, campos_conhecidos)
                if not registrar_erro(
                    f"linha {numero}: {caminho_erro} "
                    f"não atende ao schema ({erro.validator})"
                ):
                    break
            if truncado:
                break
        except RecursionError:
            if not registrar_erro(
                f"linha {numero}: estrutura excede a profundidade de validação"
            ):
                break
    return quantidade, erros


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Valida eventos JSONL previamente sanitizados da VTX-293."
    )
    parser.add_argument("arquivo", type=Path, help="arquivo JSONL local já sanitizado")
    args = parser.parse_args(argv)

    quantidade, erros = validar_arquivo(args.arquivo)
    if erros:
        for erro in erros:
            print(erro, file=sys.stderr)
        return 1

    print(f"OK: {quantidade} evento(s) validado(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
