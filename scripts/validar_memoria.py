"""Valida metadados e frescor dos arquivos do memory bank.

Uso:
  python scripts/validar_memoria.py <arquivo-ou-diretorio>
  python scripts/validar_memoria.py --template <arquivo-ou-diretorio>
  python scripts/validar_memoria.py --checkpoint <contexto-ativo.md>
"""
import re
import sys
from datetime import date, timedelta
from pathlib import Path

VALIDADE_PADRAO_DIAS = 180
CABECALHO = re.compile(r"^## (O-\d+)\s*$")
DATA_BLOCO = re.compile(r"^- Data: (\S+)\s*$")
LINHA_SIMPLES = re.compile(r"^(\d{4}-\d{2}-\d{2}) \|")
DATA_PLACEHOLDER = re.compile(r"^- (?:Revisado em|Atualizado em|Data|Desde): AAAA-MM-DD\s*$")
CAMPOS = {
    "Responsável": re.compile(r"^- Responsável: (.+?)\s*$"),
    "Revisado em": re.compile(r"^- Revisado em: (\S+)\s*$"),
    "Validade (dias)": re.compile(r"^- Validade \(dias\): (\d+)\s*$"),
}


def _conferir_data(valor, rotulo, hoje, validade, erros):
    try:
        data = date.fromisoformat(valor)
    except ValueError:
        erros.append(f"data inválida em {rotulo}: {valor}")
        return
    if data > hoje:
        erros.append(f"data futura em {rotulo}: {valor}")
    elif data < hoje - timedelta(days=validade):
        erros.append(f"vencida: {rotulo} ({valor}; validade {validade} dias)")


def validar(linhas, hoje=None):
    """Compatibilidade: valida datas de observações no formato legado."""
    hoje = hoje or date.today()
    erros = []
    bloco = None
    bloco_tem_data = True
    for linha in linhas:
        cab = CABECALHO.match(linha)
        if cab:
            if bloco and not bloco_tem_data:
                erros.append(f"sem data: {bloco}")
            bloco, bloco_tem_data = cab.group(1), False
            continue
        m = DATA_BLOCO.match(linha.strip())
        if m and bloco:
            bloco_tem_data = True
            if m.group(1) != "AAAA-MM-DD":
                _conferir_data(m.group(1), bloco, hoje, VALIDADE_PADRAO_DIAS, erros)
            continue
        m = LINHA_SIMPLES.match(linha.strip())
        if m:
            _conferir_data(m.group(1), linha.strip()[:60], hoje, VALIDADE_PADRAO_DIAS, erros)
    if bloco and not bloco_tem_data:
        erros.append(f"sem data: {bloco}")
    return erros


def validar_arquivo(caminho, hoje=None, permitir_modelo=False):
    hoje = hoje or date.today()
    linhas = Path(caminho).read_text(encoding="utf-8").splitlines()
    erros = []
    valores = {}
    for rotulo, padrao in CAMPOS.items():
        encontrados = [m.group(1) for linha in linhas if (m := padrao.match(linha.strip()))]
        if len(encontrados) != 1:
            erros.append(f"{caminho}: esperado exatamente um campo '{rotulo}'")
        else:
            valores[rotulo] = encontrados[0]
    if erros:
        return erros

    responsavel = valores["Responsável"]
    if not responsavel.strip() or (
        not permitir_modelo and ("<" in responsavel or ">" in responsavel)
    ):
        erros.append(f"{caminho}: responsável ausente ou placeholder")
    revisado = valores["Revisado em"]
    validade = int(valores["Validade (dias)"])
    if validade <= 0:
        erros.append(f"{caminho}: validade deve ser maior que zero")
    if revisado == "AAAA-MM-DD" and permitir_modelo:
        pass
    else:
        _conferir_data(revisado, f"{caminho} (revisado em)", hoje, validade, erros)
    return erros


def validar_checkpoint(caminho):
    """Valida se um checkpoint ativo permite retomada sem a conversa anterior."""
    caminho = Path(caminho)
    texto = caminho.read_text(encoding="utf-8")
    campos = (
        "Incremento / tarefa",
        "Objetivo atual",
        "Feito com evidência",
        "Próximo passo exato",
        "Não repetir",
        "Bloqueios",
    )
    estados = re.findall(r"^- Estado: (ativo|inativo)\s*$", texto, re.MULTILINE)
    if len(estados) != 1:
        return [f"{caminho}: checkpoint exige exatamente um Estado 'ativo' ou 'inativo'"]
    if estados[0] == "inativo":
        return []
    erros = []
    for campo in campos:
        encontrados = re.findall(
            rf"^- {re.escape(campo)}: (.+?)\s*$", texto, re.MULTILINE
        )
        if len(encontrados) != 1:
            erros.append(f"{caminho}: checkpoint ativo exige exatamente um campo '{campo}'")
        elif not encontrados[0].strip() or "<" in encontrados[0] or ">" in encontrados[0]:
            erros.append(f"{caminho}: campo '{campo}' vazio ou placeholder")
    atualizado = re.findall(r"^- Atualizado em: (\S+)\s*$", texto, re.MULTILINE)
    if len(atualizado) != 1:
        erros.append(f"{caminho}: checkpoint ativo exige exatamente um 'Atualizado em'")
    else:
        try:
            data = date.fromisoformat(atualizado[0])
        except ValueError:
            erros.append(f"{caminho}: 'Atualizado em' deve usar AAAA-MM-DD")
        else:
            if data > date.today():
                erros.append(f"{caminho}: 'Atualizado em' no futuro ({atualizado[0]})")
    return erros


def validar_memoria(caminho, hoje=None, permitir_modelo=False):
    caminho = Path(caminho)
    arquivos = sorted(caminho.glob("*.md")) if caminho.is_dir() else [caminho]
    if not arquivos:
        return [f"{caminho}: nenhum arquivo Markdown encontrado"]
    erros = []
    for arquivo in arquivos:
        if not permitir_modelo:
            for numero, linha in enumerate(arquivo.read_text(encoding="utf-8").splitlines(), 1):
                if DATA_PLACEHOLDER.match(linha.strip()):
                    erros.append(f"{arquivo}:{numero}: placeholder de data não permitido")
        erros.extend(validar_arquivo(arquivo, hoje, permitir_modelo))
        if arquivo.name == "observacoes.md":
            texto = arquivo.read_text(encoding="utf-8")
            if not permitir_modelo:
                for placeholder in (
                    "- Data: AAAA-MM-DD",
                    "- Desde: AAAA-MM-DD",
                    "- Atualizado em: AAAA-MM-DD",
                ):
                    if placeholder in texto:
                        erros.append(
                            f"{arquivo}: placeholder de data não permitido fora dos modelos ({placeholder})"
                        )
            erros.extend(
                f"{arquivo}: {erro}"
                for erro in validar(texto.splitlines(), hoje)
            )
    return erros


def main(argv):
    if len(argv) == 3 and argv[1] == "--checkpoint":
        caminho = Path(argv[2])
        erros = validar_checkpoint(caminho)
        if erros:
            raise SystemExit("\n".join(erros))
        print("checkpoint ok")
        texto = caminho.read_text(encoding="utf-8")
        if re.search(r"^- Estado: ativo\s*$", texto, re.MULTILINE):
            proximo = re.search(
                r"^- Próximo passo exato: (.+?)\s*$", texto, re.MULTILINE
            )
            print(f"Próximo passo: {proximo.group(1)}")
        else:
            print("Checkpoint inativo; não há retomada pendente.")
        return
    permitir_modelo = len(argv) > 1 and argv[1] == "--template"
    args = argv[2:] if permitir_modelo else argv[1:]
    if len(args) != 1:
        raise SystemExit(__doc__)
    erros = validar_memoria(args[0], permitir_modelo=permitir_modelo)
    if erros:
        raise SystemExit("\n".join(erros))
    print("memória ok")


if __name__ == "__main__":
    main(sys.argv)
