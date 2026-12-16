"""Valida contratos condicionais dos documentos do template de projeto."""

import argparse
import re
from pathlib import Path

import yaml

DOCUMENTOS = {
    "arquitetura": "docs/arquitetura.md",
    "plano": "docs/plano.md",
    "runbook": "docs/runbook.md",
    "suporte": "docs/suporte.md",
    "encerramento": "docs/checklist-encerramento.md",
    "instrucoes": "docs/instrucoes-template.md",
}
VALORES = {
    "tipo_projeto": {"interno", "cliente"},
    "risco": {"baixo", "medio", "alto"},
    "etapa": {"descoberta", "arquitetura", "planejamento", "implementacao", "operacao"},
}
CAMPOS = (
    "tipo_projeto",
    "risco",
    "etapa",
    "aplicabilidade",
    "responsavel",
    "evidencia",
    "gate",
)
PADRAO_CONTRATO = re.compile(r"<!--\s*vtx-contract\s*\n(.*?)\n-->", re.DOTALL)


def _obrigatorio(documento: str, perfil: dict) -> bool:
    """Aplica os gates; instruções complementares são específicas do template Python."""
    if documento in {"arquitetura", "plano"}:
        return True
    if documento == "instrucoes":
        return False
    if documento == "runbook":
        return perfil["risco"] == "alto" or perfil["etapa"] == "operacao"
    if documento in {"suporte", "encerramento"}:
        return perfil["tipo_projeto"] == "cliente"
    return False


def validar(raiz: Path) -> list[str]:
    """Retorna omissões e inconsistências sem alterar os arquivos do projeto."""
    raiz = Path(raiz).resolve()
    perfil_path = raiz / "docs/perfil-projeto.yaml"
    if not perfil_path.is_file():
        return ["docs/perfil-projeto.yaml: perfil ausente"]

    try:
        perfil = yaml.safe_load(perfil_path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as erro:
        return [f"docs/perfil-projeto.yaml: YAML inválido ({erro})"]
    if not isinstance(perfil, dict):
        return ["docs/perfil-projeto.yaml: deve conter um objeto"]

    erros = []
    for campo, permitidos in VALORES.items():
        valor = perfil.get(campo)
        if not isinstance(valor, str) or valor not in permitidos:
            erros.append(
                f"docs/perfil-projeto.yaml: {campo} deve ser um de {sorted(permitidos)}"
            )
    if erros:
        return erros

    for nome, relativo in DOCUMENTOS.items():
        caminho = raiz / relativo
        obrigatorio = _obrigatorio(nome, perfil)
        if not caminho.is_file():
            if obrigatorio:
                erros.append(f"{relativo}: documento obrigatório ausente")
            continue
        conteudo = caminho.read_text(encoding="utf-8")
        blocos = PADRAO_CONTRATO.findall(conteudo)
        if len(blocos) != 1:
            erros.append(f"{relativo}: deve conter exatamente um bloco vtx-contract")
            continue
        try:
            contrato = yaml.safe_load(blocos[0])
        except yaml.YAMLError:
            erros.append(f"{relativo}: bloco vtx-contract com YAML inválido")
            continue
        if not isinstance(contrato, dict):
            erros.append(f"{relativo}: bloco vtx-contract deve ser um objeto")
            continue

        for campo in CAMPOS:
            valor = contrato.get(campo)
            if not isinstance(valor, str) or not valor.strip():
                erros.append(f"{relativo}: campo obrigatório ausente: {campo}")
        for campo in ("tipo_projeto", "risco", "etapa"):
            if contrato.get(campo) != perfil[campo]:
                erros.append(f"{relativo}: {campo} diverge de docs/perfil-projeto.yaml")

        aplicabilidade = contrato.get("aplicabilidade")
        if not isinstance(aplicabilidade, str) or aplicabilidade not in {
            "aplicavel",
            "nao_aplicavel",
        }:
            erros.append(f"{relativo}: aplicabilidade deve ser aplicavel ou nao_aplicavel")
        elif obrigatorio and aplicabilidade != "aplicavel":
            erros.append(f"{relativo}: documento condicional deve ser aplicável neste perfil")
        elif aplicabilidade == "nao_aplicavel":
            justificativa = contrato.get("justificativa")
            if not isinstance(justificativa, str) or len(justificativa.strip()) < 20:
                erros.append(f"{relativo}: não aplicável exige justificativa objetiva (mínimo 20 caracteres)")

        gate = contrato.get("gate")
        if not isinstance(gate, str):
            gate = ""
        if (
            perfil["risco"] == "alto"
            and nome in {"arquitetura", "runbook"}
            and aplicabilidade == "aplicavel"
            and "segurança" not in gate.casefold()
        ):
            erros.append(f"{relativo}: risco alto exige gate explícito de revisão de segurança")

    return erros


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "templates/projeto",
        help="raiz do projeto gerado ou template a validar",
    )
    args = parser.parse_args()
    erros = validar(args.root)
    if erros:
        print("\n".join(erros))
        return 1
    print(f"Contratos válidos: {args.root}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
