"""Valida eventos JSONL já sanitizados contra o contrato VTX-293.

O comando é somente leitura e não sanitiza nem torna logs brutos seguros.
"""

from __future__ import annotations

import argparse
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
    """Valida JSONL por linha, com limites de arquivo e registro e sem carga integral."""
    try:
        if caminho.stat().st_size > MAX_ARQUIVO_BYTES:
            return 0, ["arquivo excede o limite de tamanho permitido"]
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        jsonschema.Draft202012Validator.check_schema(schema)
        validador = jsonschema.Draft202012Validator(
            schema, format_checker=jsonschema.FormatChecker()
        )
        campos_conhecidos = set(schema.get("properties", {}))
    except (
        OSError,
        UnicodeError,
        json.JSONDecodeError,
        jsonschema.SchemaError,
        RecursionError,
    ):
        return 0, ["não foi possível ler o arquivo ou o schema"]

    quantidade = 0
    erros: list[str] = []
    truncado = False
    bytes_lidos = 0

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

    try:
        with caminho.open("rb") as arquivo:
            numero = 0
            while True:
                # O limite de leitura inclui espaço para CRLF; uma linha maior
                # é descartada até LF sem ser carregada integralmente.
                bruta = arquivo.readline(MAX_LINHA_BYTES + 2)
                if not bruta:
                    break
                bytes_lidos += len(bruta)
                if bytes_lidos > MAX_ARQUIVO_BYTES:
                    return 0, ["arquivo excede o limite de tamanho permitido"]
                numero += 1

                excedeu_linha = False
                if (
                    len(bruta) == MAX_LINHA_BYTES + 2
                    and not bruta.endswith(b"\n")
                ):
                    excedeu_linha = True
                    while bruta and not bruta.endswith(b"\n"):
                        bruta = arquivo.readline(MAX_LINHA_BYTES + 2)
                        bytes_lidos += len(bruta)
                        if bytes_lidos > MAX_ARQUIVO_BYTES:
                            return 0, ["arquivo excede o limite de tamanho permitido"]

                conteudo_linha = bruta[:-1] if bruta.endswith(b"\n") else bruta
                if conteudo_linha.endswith(b"\r"):
                    conteudo_linha = conteudo_linha[:-1]
                if len(conteudo_linha) > MAX_LINHA_BYTES:
                    excedeu_linha = True
                if excedeu_linha:
                    if not registrar_erro(
                        f"linha {numero}: excede o limite de tamanho permitido"
                    ):
                        break
                    continue

                try:
                    linha = conteudo_linha.decode("utf-8")
                except UnicodeDecodeError:
                    if not registrar_erro(f"linha {numero}: UTF-8 inválido"):
                        break
                    continue
                if not linha.strip(" \t\r"):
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
                except json.JSONDecodeError:
                    diagnostico = "JSON malformado"
                except JSONDuplicadoError:
                    diagnostico = "JSON contém chave duplicada"
                except JSONConstanteInvalidaError:
                    diagnostico = "constante JSON não permitida"
                except JSONNumeroInvalidoError:
                    diagnostico = "inteiro JSON excede limite de dígitos"
                except JSONUnicodeInvalidoError:
                    diagnostico = "Unicode inválido (surrogate isolado)"
                else:
                    diagnostico = ""
                if diagnostico:
                    if not registrar_erro(f"linha {numero}: {diagnostico}"):
                        break
                    continue

                quantidade += 1
                if not isinstance(evento, dict):
                    if not registrar_erro(f"linha {numero}: $ deve ser um objeto JSON"):
                        break
                    continue

                try:
                    # iter_errors é consumido sob demanda, sem materializar a coleção.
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
    except (OSError, UnicodeError):
        return 0, ["não foi possível ler o arquivo ou o schema"]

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
