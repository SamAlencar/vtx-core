"""VTX-218: o stack de referência e o template web dizem o mesmo.

Lê a tabela "2.1 Versões fixadas" de knowledge/tecnologia/stack-de-referencia.md
e compara com templates/web-next (package.json, .nvmrc, ci.yml) e com os jobs
do template no CI raiz (.github/workflows/testes.yml).
"""

import json
import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
DOC = RAIZ / "knowledge/tecnologia/stack-de-referencia.md"
TEMPLATE = RAIZ / "templates/web-next"
CI_RAIZ = RAIZ / ".github/workflows/testes.yml"


def versoes_do_documento() -> dict[str, str]:
    texto = DOC.read_text(encoding="utf-8")
    secao = texto.split("### 2.1 Versões fixadas", 1)
    if len(secao) != 2:
        raise AssertionError("seção '### 2.1 Versões fixadas' não encontrada")
    corpo = secao[1].split("\n## ", 1)[0]
    linhas = {}
    for linha in corpo.splitlines():
        m = re.match(r"^\|\s*([^|]+?)\s*\|\s*`([^`]+)`\s*\|", linha)
        if m:
            linhas[m.group(1)] = m.group(2)
    return linhas


def major_minor(spec: str) -> str:
    return re.sub(r"^[\^~>=<\s]+", "", spec)


def node_dos_jobs(yml: str, jobs: list[str] | None = None) -> list[str]:
    if jobs is None:
        return re.findall(r'node-version:\s*"?([^"\s]+)"?', yml)
    achadas = []
    for job in jobs:
        bloco = re.split(rf"\n  {re.escape(job)}:\n", yml, maxsplit=1)
        if len(bloco) != 2:
            raise AssertionError(f"job {job} não encontrado no CI raiz")
        proximo = re.split(r"\n  [a-z0-9-]+:\n", bloco[1], maxsplit=1)[0]
        achadas += re.findall(r'node-version:\s*"?([^"\s]+)"?', proximo)
    return achadas


class TesteStackReferencia(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = versoes_do_documento()
        cls.pkg = json.loads((TEMPLATE / "package.json").read_text(encoding="utf-8"))
        cls.deps = {**cls.pkg.get("dependencies", {}), **cls.pkg.get("devDependencies", {})}

    def test_documento_tem_as_linhas(self):
        for chave in ["Gerenciador de pacotes", "Node.js", "Next.js", "React", "Tailwind CSS", "Zod"]:
            self.assertIn(chave, self.doc)

    def test_gerenciador(self):
        gerenciador = self.doc["Gerenciador de pacotes"]
        self.assertTrue(self.pkg.get("packageManager", "").startswith(f"{gerenciador}@"))
        if gerenciador == "npm":
            self.assertTrue((TEMPLATE / "package-lock.json").is_file())
        texto = DOC.read_text(encoding="utf-8")
        outro = "pnpm" if gerenciador == "npm" else "npm"
        self.assertNotRegex(texto, rf"`{outro}` como gerenciador")
        ci = (TEMPLATE / ".github/workflows/ci.yml").read_text(encoding="utf-8")
        self.assertIn(f"{gerenciador} ci", ci)
        self.assertNotIn(f"{outro} install", ci)

    def test_node(self):
        node = self.doc["Node.js"]
        self.assertEqual(self.pkg.get("engines", {}).get("node"), f"{node}.x")
        self.assertEqual((TEMPLATE / ".nvmrc").read_text(encoding="utf-8").strip(), node)
        ci = (TEMPLATE / ".github/workflows/ci.yml").read_text(encoding="utf-8")
        self.assertEqual(set(node_dos_jobs(ci)), {node})
        raiz = CI_RAIZ.read_text(encoding="utf-8")
        self.assertEqual(set(node_dos_jobs(raiz, ["web-next", "web-gerado"])), {node})

    def test_bibliotecas(self):
        for nome, pacote in [("Next.js", "next"), ("React", "react"), ("Tailwind CSS", "tailwindcss"), ("Zod", "zod")]:
            with self.subTest(pacote=pacote):
                instalada = major_minor(self.deps[pacote])
                fixada = self.doc[nome]
                self.assertTrue(
                    instalada == fixada or instalada.startswith(fixada + "."),
                    f"{pacote}: documento diz {fixada}, package.json tem {self.deps[pacote]}",
                )
                self.assertTrue(self.deps[pacote].startswith("^"), "faixa ^ mantém o major fixado")


if __name__ == "__main__":
    unittest.main()
