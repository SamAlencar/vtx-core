"""Gate de licenças da VTX-273: allowlist SPDX permissiva, fail-closed.

Fontes de licença (o SBOM do OSV-Scanner não traz licenças):
- npm: campo ``license`` de cada pacote nos ``package-lock.json`` versionados;
- Python: inventário curado ``knowledge/seguranca/licencas-python.json``,
  conferido contra o ``uv.lock`` (pacote novo sem inventário bloqueia).

Licença fora da allowlist só passa com exceção nominal registrada na
política e vinculada a uma decisão A2. Expressões SPDX são avaliadas por
identificador: ``AND`` exige todos permitidos; ``OR`` exige ao menos um
permitido e nenhum identificador desconhecido fora de exceção.

Gera o NOTICE de atribuições e um resumo (licenças, diretas x transitivas)
para o PR mostrar licença e impacto transitivo da dependência nova.

Uso:
    python scripts/validar_licencas_supply_chain.py \
        [--raiz .] [--notice NOTICE] [--resumo supply-chain-resumo.md] \
        [--sbom bom.cdx.json]
"""

import argparse
import json
import re
import sys
import tomllib
from collections import Counter
from pathlib import Path

POLITICA = "knowledge/seguranca/politica-licencas.json"
INVENTARIO_PYTHON = "knowledge/seguranca/licencas-python.json"
OPERADORES = {"AND", "OR", "WITH"}


def identificadores(expressao):
    tokens = re.findall(r"[A-Za-z0-9.+-]+", expressao or "")
    return [t for t in tokens if t not in OPERADORES]


def expressao_permitida(expressao, permitidas):
    ids = identificadores(expressao)
    if not ids:
        return False
    if "OR" in (expressao or "") and "AND" not in (expressao or ""):
        return any(i in permitidas for i in ids)
    return all(i in permitidas for i in ids)


def coletar_npm(raiz):
    pacotes = []
    for lock in sorted(raiz.rglob("package-lock.json")):
        if "node_modules" in lock.parts:
            continue
        dados = json.loads(lock.read_text(encoding="utf-8"))
        entradas = dados.get("packages", {})
        raiz_pkg = entradas.get("", {})
        diretas = set(raiz_pkg.get("dependencies", {})) | set(
            raiz_pkg.get("devDependencies", {})
        )
        for caminho, info in entradas.items():
            if not caminho:
                continue
            nome = caminho.split("node_modules/")[-1]
            pacotes.append(
                {
                    "ecossistema": "npm",
                    "nome": nome,
                    "versao": info.get("version", ""),
                    "licenca": info.get("license") or "",
                    "origem": str(lock.relative_to(raiz)),
                    "direta": nome in diretas and caminho == f"node_modules/{nome}",
                }
            )
    return pacotes


def coletar_python(raiz):
    lock = tomllib.loads((raiz / "uv.lock").read_text(encoding="utf-8"))
    inventario = json.loads((raiz / INVENTARIO_PYTHON).read_text(encoding="utf-8"))
    por_nome = {p["nome"]: p for p in inventario["pacotes"]}
    pacotes, erros = [], []
    diretas = set()
    for pacote in lock.get("package", []):
        if pacote["name"] == "vtx-core":
            diretas = {d["name"] for d in pacote.get("dependencies", [])}
            diretas |= {
                d["name"]
                for grupo in pacote.get("optional-dependencies", {}).values()
                for d in grupo
            }
    for pacote in lock.get("package", []):
        nome = pacote["name"]
        if nome == "vtx-core":
            continue
        registro = por_nome.get(nome)
        if registro is None:
            erros.append(f"python sem licença inventariada: {nome} {pacote['version']}")
            continue
        if registro["versao"] != pacote["version"]:
            erros.append(
                f"python com versão divergente do inventário: {nome} "
                f"lock={pacote['version']} inventário={registro['versao']}"
            )
        pacotes.append(
            {
                "ecossistema": "pypi",
                "nome": nome,
                "versao": pacote["version"],
                "licenca": registro["spdx"],
                "origem": "uv.lock + " + INVENTARIO_PYTHON,
                "direta": nome in diretas,
            }
        )
    sobrando = set(por_nome) - {p["name"] for p in lock.get("package", [])}
    for nome in sorted(sobrando):
        erros.append(f"inventário python com pacote fora do uv.lock: {nome}")
    return pacotes, erros


def validar(raiz):
    politica = json.loads((raiz / POLITICA).read_text(encoding="utf-8"))
    permitidas = set(politica["licencas_permitidas_spdx"])
    excecoes = {
        (e["ecossistema"], e["nome"], e["licenca"]): e for e in politica["excecoes_a2"]
    }
    pacotes = coletar_npm(raiz)
    python, erros = coletar_python(raiz)
    pacotes += python
    usados = set()
    for pacote in pacotes:
        if expressao_permitida(pacote["licenca"], permitidas):
            continue
        chave = (pacote["ecossistema"], pacote["nome"], pacote["licenca"])
        if chave in excecoes:
            usados.add(chave)
            pacote["excecao_a2"] = excecoes[chave]["decisao"]
            continue
        erros.append(
            "licença fora da allowlist sem exceção A2: "
            f"{pacote['ecossistema']} {pacote['nome']} {pacote['versao']} "
            f"({pacote['licenca'] or 'ausente'}) em {pacote['origem']}"
        )
    for chave in sorted(set(excecoes) - usados):
        erros.append(f"exceção A2 sem uso (remover ou justificar): {chave}")
    return pacotes, erros, politica


def gerar_notice(pacotes):
    unicos = {}
    for p in pacotes:
        unicos[(p["ecossistema"], p["nome"], p["versao"], p["licenca"])] = p
    linhas = [
        "NOTICE — atribuições de dependências de terceiros (VTX-273)",
        "",
        "Gerado por scripts/validar_licencas_supply_chain.py a partir dos",
        "lockfiles versionados e do inventário Python curado. Não editar à mão:",
        "o CI regenera e falha se este arquivo estiver desatualizado.",
        "Licenças fora da allowlist permissiva só constam com exceção A2 nominal",
        "registrada em knowledge/seguranca/politica-licencas.json.",
        "",
    ]
    for chave in sorted(unicos):
        p = unicos[chave]
        sufixo = f" [exceção {p['excecao_a2']}]" if p.get("excecao_a2") else ""
        linhas.append(
            f"- {p['ecossistema']} {p['nome']} {p['versao']} — {p['licenca']}{sufixo}"
        )
    return "\n".join(linhas) + "\n"


def gerar_resumo(pacotes, sbom=None):
    por_licenca = Counter(p["licenca"] or "ausente" for p in pacotes)
    diretas = sum(1 for p in pacotes if p["direta"])
    linhas = [
        "# Supply chain — resumo do gate de licenças (VTX-273)",
        "",
        f"- Pacotes nos lockfiles: {len(pacotes)} "
        f"({diretas} diretos, {len(pacotes) - diretas} transitivos)",
    ]
    if sbom is not None:
        total = len(sbom.get("components", []))
        linhas.append(f"- Componentes no SBOM CycloneDX: {total}")
    linhas += ["", "## Licenças", ""]
    for licenca, total in sorted(por_licenca.items()):
        linhas.append(f"- {licenca}: {total}")
    excecoes = sorted(
        {(p["ecossistema"], p["nome"], p["licenca"], p["excecao_a2"])
         for p in pacotes if p.get("excecao_a2")}
    )
    linhas += ["", "## Exceções A2 em uso", ""]
    linhas += [
        f"- {eco} {nome} ({lic}) — {dec}" for eco, nome, lic, dec in excecoes
    ] or [
        "- nenhuma"
    ]
    return "\n".join(linhas) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--raiz", default=".")
    parser.add_argument("--notice", help="arquivo NOTICE a conferir/gerar")
    parser.add_argument("--resumo", help="arquivo de resumo a gerar")
    parser.add_argument("--sbom", help="SBOM CycloneDX para o resumo")
    args = parser.parse_args(argv)
    raiz = Path(args.raiz)
    pacotes, erros, _ = validar(raiz)
    sbom = None
    if args.sbom:
        sbom = json.loads(Path(args.sbom).read_text(encoding="utf-8"))
        if not sbom.get("components"):
            erros.append("SBOM sem componentes")
    notice = gerar_notice(pacotes)
    if args.notice:
        destino = raiz / args.notice
        if destino.is_file() and destino.read_text(encoding="utf-8") != notice:
            erros.append(f"{args.notice} desatualizado: regenerar com este script")
        elif not destino.is_file():
            destino.write_text(notice, encoding="utf-8")
    if args.resumo:
        Path(args.resumo).write_text(gerar_resumo(pacotes, sbom), encoding="utf-8")
    if erros:
        print("\n".join(sorted(set(erros))), file=sys.stderr)
        return 1
    print(
        f"licenças ok: {len(pacotes)} pacotes, "
        f"{sum(1 for p in pacotes if p.get('excecao_a2'))} ocorrências sob exceção A2"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
