"""VTX-219: arquivo citado num SKILL.md não pode estar escondido pelo .cursorignore.

A semântica gitignore (negações, ordem, padrões de pasta) vem do próprio git:
um repositório temporário usa o .cursorignore como .gitignore e
`git check-ignore --no-index` diz o que fica escondido.
"""
from __future__ import annotations

import re
import shutil
import subprocess
import tempfile
import unittest
from fnmatch import fnmatch
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
SKILLS = RAIZ / ".cursor" / "skills"
IGNORES = (RAIZ / ".cursorignore", RAIZ / "knowledge" / "templates" / "cursor" / ".cursorignore")

# Citado como regra ("lockfile versionado"), não como leitura do agente; segue fora do contexto.
IGNORADOS_DE_PROPOSITO = {".cursor/skills/ifc-web/package-lock.json"}

_CITACAO = re.compile(r"`([^`\n]+)`|\]\(([^)\s]+)\)")


def _versionados() -> list[str]:
    saida = subprocess.run(["git", "ls-files", "-z"], cwd=RAIZ, capture_output=True, check=True)
    return [p for p in saida.stdout.decode().split("\0") if p]


def _resolver(palavra: str, base: str, versionados: list[str]) -> set[str]:
    palavra = palavra.strip("()<>,;:'\"").rstrip(".").removeprefix("./")
    if not palavra or "://" in palavra or palavra.startswith("#"):
        return set()
    achados: set[str] = set()
    for prefixo in (f"{base}/", ""):
        alvo = prefixo + palavra
        if any(c in alvo for c in "*?["):
            achados |= {p for p in versionados if fnmatch(p, alvo)}
        elif alvo.endswith("/"):
            achados |= {p for p in versionados if p.startswith(alvo)}
        elif alvo in versionados:
            achados.add(alvo)
        else:
            achados |= {p for p in versionados if p.startswith(alvo + "/")}
        if achados:
            break
    return achados


def arquivos_citados() -> set[str]:
    """Arquivos versionados citados (entre crases ou em links) nos SKILL.md."""
    versionados = _versionados()
    citados: set[str] = set()
    for skill in sorted(SKILLS.glob("*/SKILL.md")):
        base = skill.parent.relative_to(RAIZ).as_posix()
        for m in _CITACAO.finditer(skill.read_text(encoding="utf-8")):
            for palavra in (m.group(1) or m.group(2)).split():
                citados |= _resolver(palavra, base, versionados)
    return citados


def escondidos(cursorignore: Path, caminhos: set[str]) -> set[str]:
    """Caminhos que o cursorignore esconde, pela semântica do gitignore."""
    tmp = Path(tempfile.mkdtemp())
    try:
        subprocess.run(["git", "init", "-q"], cwd=tmp, check=True)
        shutil.copyfile(cursorignore, tmp / ".gitignore")
        r = subprocess.run(["git", "check-ignore", "--no-index", "--stdin"], check=False, cwd=tmp,
                           input="\n".join(sorted(caminhos)), capture_output=True, text=True)
        if r.returncode not in (0, 1):
            raise RuntimeError(r.stderr)
        return set(r.stdout.split())
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


class TestCursorignoreSkills(unittest.TestCase):
    def test_extrator_acha_citacoes_conhecidas(self):
        citados = arquivos_citados()
        for p in (".cursor/skills/ifc-web/extrair.mjs", ".cursor/skills/diagramas/templates/arquitetura.html",
                  ".cursor/skills/ifc-python/medir_objetos.py", "tests/test_ifc_python.py",
                  ".cursor/skills/ifc-web/fixtures/parede-ifc4.ifc"):
            self.assertIn(p, citados)

    def test_semantica_gitignore_com_negacao(self):
        for path in IGNORES:
            fora = escondidos(path, {"a/b.ifc", ".cursor/skills/x/fixtures/m.ifc",
                                     ".cursor/skills/x/fixtures/.env", "node_modules/a.js"})
            self.assertEqual(fora, {"a/b.ifc", ".cursor/skills/x/fixtures/.env", "node_modules/a.js"}, path)

    def test_arquivos_citados_em_skills_visiveis(self):
        citados = arquivos_citados() - IGNORADOS_DE_PROPOSITO
        for path in IGNORES:
            self.assertEqual(escondidos(path, citados), set(), f"{path.relative_to(RAIZ)} esconde arquivo citado")


if __name__ == "__main__":
    unittest.main()
