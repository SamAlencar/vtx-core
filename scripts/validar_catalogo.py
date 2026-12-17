"""Valida recursos externos e metadados de maturidade da knowledge.

Uso: python scripts/validar_catalogo.py
"""
import re
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OBRIGATORIOS = [
    "id", "nome", "link", "licenca", "status", "uso_agentes",
    "riscos", "responsavel", "revisado_em",
]
DOC_FIELDS = (
    "tipo", "maturidade", "proprietario", "revisado_em",
    "revisar_em_dias", "evidencia",
)
MATURIDADES = {"rascunho", "experimental", "validado", "obsoleto"}
TIPOS = {
    "processo", "politica", "guia", "referencia", "template",
    "ferramenta", "arquitetura", "relatorio",
}

CLASSES_USO = {"operacional", "desenvolvimento", "historico"}
CARGAS_USO = {"prioritaria_enxuta", "sob_demanda"}

# Revisão pelo menos anual: intervalo maior esconde revisão vencida.
REVISAR_EM_DIAS_MAXIMO = 365
DATA_CANONICA = re.compile(r"\d{4}-\d{2}-\d{2}")
# Só o índice e o roadmap da raiz são estruturais; homônimos em
# subdiretório são documentos comuns e precisam de registro.
ESTRUTURAIS = {"knowledge/INDEX.md", "knowledge/ROADMAP.md"}
EXTENSOES_DOCUMENTO = {".md", ".markdown", ".mdx", ".mdown"}


def validar_uso(item):
    """Valida classificação de navegação/carga; ausência é retrocompatível."""
    if "uso" not in item:
        return []
    uso = item["uso"]
    if not isinstance(uso, dict):
        return ["uso deve ser um objeto"]
    erros = []
    obrigatorios = ("classe", "carga", "criterio", "quando", "nao_carregar_por_padrao")
    for campo in obrigatorios:
        valor = uso.get(campo)
        if not isinstance(valor, str) or not valor.strip():
            erros.append(f"uso.{campo} ausente ou inválido")
    classe = uso.get("classe")
    carga = uso.get("carga")
    if classe is not None and (
        not isinstance(classe, str) or classe not in CLASSES_USO
    ):
        erros.append(f"uso.classe inválida: {classe}")
    if carga is not None and (
        not isinstance(carga, str) or carga not in CARGAS_USO
    ):
        erros.append(f"uso.carga inválida: {carga}")
    if (
        isinstance(classe, str)
        and classe in ("desenvolvimento", "historico")
        and carga != "sob_demanda"
    ):
        erros.append(f"uso.carga deve ser sob_demanda para {classe}")
    return erros


def validar(recursos):
    erros = []
    vistos = set()
    for recurso in recursos:
        rid = recurso.get("id", "?")
        if rid in vistos:
            erros.append(f"{rid}: id duplicado")
        vistos.add(rid)
        for campo in OBRIGATORIOS:
            if not recurso.get(campo):
                erros.append(f"{rid}: falta {campo}")
        licenca = str(recurso.get("licenca", "")).lower()
        sem_licenca = any(
            termo in licenca
            for termo in (
                "não declarada", "sem licença", "desconhecida",
                "source-available",
            )
        )
        if recurso.get("status") == "adotado" and sem_licenca:
            erros.append(f"{rid}: adotado sem licença declarada")
    return erros


def validar_documentos(catalogo, root=ROOT, hoje=None):
    """Retorna achados; ausência de registro é reportada, não inventada."""
    hoje = hoje or date.today()
    erros = []
    if not isinstance(catalogo, dict):
        return ["catálogo: raiz deve ser um objeto"]
    if "documentos" not in catalogo:
        return ["documentos: coleção ausente"]
    registros = catalogo["documentos"]
    if not isinstance(registros, list):
        return ["documentos: coleção deve ser uma lista"]
    por_caminho = {}
    for indice, item in enumerate(registros):
        if not isinstance(item, dict):
            erros.append(f"documentos[{indice}]: registro deve ser objeto")
            continue
        caminho = item.get("caminho")
        if not isinstance(caminho, str) or not caminho.strip():
            erros.append(f"documentos[{indice}]: caminho inválido")
            continue
        if caminho in por_caminho:
            erros.append(f"{caminho}: registro duplicado")
        por_caminho[caminho] = item
        curadoria = item.get("curadoria")
        erros.extend(f"{caminho}: {erro}" for erro in validar_uso(item))
        if curadoria not in (None, "pendente"):
            erros.append(f"{caminho}: curadoria inválida: {curadoria}")
        campos_texto = (
            ("tipo", "evidencia")
            if curadoria == "pendente"
            else ("tipo", "maturidade", "proprietario", "revisado_em", "evidencia")
        )
        for campo in campos_texto:
            valor = item.get(campo)
            if valor is None or valor == "":
                erros.append(f"{caminho}: metadado ausente: {campo}")
            elif not isinstance(valor, str) or not valor.strip():
                erros.append(f"{caminho}: metadado inválido: {campo}")
        intervalo = item.get("revisar_em_dias")
        if curadoria != "pendente":
            if intervalo is None:
                erros.append(f"{caminho}: metadado ausente: revisar_em_dias")
            elif (
                isinstance(intervalo, bool)
                or not isinstance(intervalo, int)
                or not 1 <= intervalo <= REVISAR_EM_DIAS_MAXIMO
            ):
                erros.append(
                    f"{caminho}: revisar_em_dias inválido "
                    f"(1 a {REVISAR_EM_DIAS_MAXIMO})"
                )
        referencias = item.get("referencias", [])
        if not isinstance(referencias, list):
            erros.append(f"{caminho}: referências devem ser uma lista")
            referencias = []
        if not referencias:
            # Evidência de maturidade/proveniência precisa de ao menos
            # uma referência verificável (A2-2026-003), completa ou não.
            rotulo = (
                "curadoria pendente" if curadoria == "pendente"
                else "registro completo"
            )
            erros.append(f"{caminho}: {rotulo} sem referências")
        if curadoria == "pendente":
            for campo in ("maturidade", "proprietario", "revisado_em", "revisar_em_dias"):
                if item.get(campo) not in (None, ""):
                    erros.append(
                        f"{caminho}: curadoria pendente não pode declarar {campo}"
                    )
        tipo = item.get("tipo")
        if tipo is not None and (
            not isinstance(tipo, str) or tipo not in TIPOS
        ):
            erros.append(f"{caminho}: tipo inválido: {tipo}")
        maturidade = item.get("maturidade")
        if maturidade is not None and (
            not isinstance(maturidade, str) or maturidade not in MATURIDADES
        ):
            erros.append(f"{caminho}: maturidade inválida: {maturidade}")
        revisado = item.get("revisado_em")
        data_revisao = None
        if revisado is not None:
            try:
                if not isinstance(revisado, str) or not DATA_CANONICA.fullmatch(
                    revisado
                ):
                    raise ValueError
                data_revisao = date.fromisoformat(revisado)
            except (TypeError, ValueError):
                erros.append(f"{caminho}: revisado_em inválido")
        if data_revisao is not None and data_revisao > hoje:
            # Revisão futura nunca vence: é metadado fabricado ou erro.
            erros.append(f"{caminho}: revisado_em no futuro")
            data_revisao = None
        if (
            curadoria != "pendente"
            and isinstance(intervalo, int)
            and not isinstance(intervalo, bool)
            and 1 <= intervalo <= REVISAR_EM_DIAS_MAXIMO
            and data_revisao is not None
            and data_revisao + timedelta(days=intervalo) < hoje
        ):
            erros.append(
                f"{caminho}: revisão vencida desde "
                f"{data_revisao + timedelta(days=intervalo)}"
            )
        referencias_vistas = set()
        destinos_vistos = {}
        try:
            documento_destino = (root / caminho).resolve()
        except (OSError, RuntimeError, ValueError):
            documento_destino = None
        for referencia in referencias:
            if not isinstance(referencia, str) or not referencia.strip():
                erros.append(f"{caminho}: referência inválida")
                continue
            if referencia in referencias_vistas:
                erros.append(f"{caminho}: referência duplicada: {referencia}")
                continue
            referencias_vistas.add(referencia)
            try:
                destino = (root / referencia).resolve()
            except (OSError, RuntimeError, ValueError):
                erros.append(
                    f"{caminho}: referência inválida ou não resolvível: {referencia}"
                )
                continue
            try:
                destino.relative_to(root.resolve())
            except ValueError:
                erros.append(
                    f"{caminho}: referência fora do repositório: {referencia}"
                )
                continue
            if not destino.is_file():
                erros.append(
                    f"{caminho}: referência quebrada: {referencia}"
                )
                continue
            if destino == documento_destino:
                # O próprio documento não é evidência verificável da
                # maturidade que ele mesmo declara.
                erros.append(
                    f"{caminho}: referência ao próprio documento "
                    f"não é evidência verificável: {referencia}"
                )
                continue
            referencia_anterior = destinos_vistos.get(destino)
            if referencia_anterior is not None:
                erros.append(
                    f"{caminho}: referência equivalente duplicada: "
                    f"{referencia} (mesmo destino de {referencia_anterior})"
                )
                continue
            destinos_vistos[destino] = referencia

    knowledge = root / "knowledge"
    arquivos = set()
    if knowledge.is_symlink():
        erros.append(
            "knowledge: link simbólico não é diretório registrável"
        )
    for path in knowledge.rglob("*"):
        rel = path.relative_to(root).as_posix()
        if path.is_symlink():
            # Symlink quebrado, para diretório ou para fora do
            # repositório não é documento registrável, e subdiretório
            # symlink esconderia documentos da descoberta.
            erros.append(
                f"{rel}: link simbólico na knowledge "
                "não é documento registrável"
            )
            if (
                path.suffix.lower() in EXTENSOES_DOCUMENTO
                and rel not in ESTRUTURAIS
            ):
                arquivos.add(rel)
            continue
        if path.suffix.lower() not in EXTENSOES_DOCUMENTO:
            continue
        if path.is_dir():
            erros.append(f"{rel}: diretório com extensão de documento")
            continue
        if not path.is_file():
            erros.append(f"{rel}: documento não é arquivo regular")
        if rel not in ESTRUTURAIS:
            arquivos.add(rel)
    for caminho in sorted(arquivos - set(por_caminho)):
        erros.append(f"{caminho}: sem registro de metadados no catálogo")
    for caminho in sorted(set(por_caminho) - arquivos):
        erros.append(f"{caminho}: catálogo aponta para documento inexistente")
    return erros


def main():
    import yaml

    recursos = yaml.safe_load(
        (ROOT / "knowledge/ferramentas/recursos.yaml").read_text(
            encoding="utf-8"
        )
    )
    catalogo = yaml.safe_load(
        (ROOT / "knowledge/catalogo.yaml").read_text(encoding="utf-8")
    )
    erros = validar(recursos["recursos"])
    erros.extend(validar_documentos(catalogo))
    if erros:
        print("\n".join(erros))
        faltantes = sum("sem registro de metadados" in erro for erro in erros)
        outros = len(erros) - faltantes
        print(
            f"\nCatálogo: {faltantes} documentos sem registro; "
            f"{outros} inconsistências de metadados/referências."
        )
        if outros:
            raise SystemExit(1)
    pendentes = sum(
        item.get("curadoria") == "pendente"
        for item in catalogo.get("documentos", [])
    )
    completos = len(catalogo.get("documentos", [])) - pendentes
    sem_registro = sum("sem registro de metadados" in erro for erro in erros)
    print(
        f"catálogo de recursos ok: {len(recursos['recursos'])} recursos; "
        f"documentos com metadados completos: {completos}; "
        f"curadoria pendente: {pendentes}; sem registro: {sem_registro}"
    )


if __name__ == "__main__":
    main()
