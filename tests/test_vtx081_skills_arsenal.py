"""VTX-081: receitas curtas em skills/ só chamam scripts existentes.

Parcial nomeada: as receitas de VTX-078/079/080 entram quando os
scripts do arsenal existirem, após a coleta da VTX-076 (até
2027-01-13). VTX-077 foi cancelada e não gera receita de scaffold.

Endurecimento de 2026-12-17: o contrato descobre o conteúdo de
``skills/`` em vez de conferir só uma lista fixa, valida cada linha
de bloco de comando (só ``python scripts/<existente>.py`` com
argumentos simples) e recusa frontmatter duplicado ou receita longa.
Skill nova fora do índice, comando fora do padrão ou arquivo extra
falham fechado, sem depender de alguém lembrar de atualizar a lista.
"""
from __future__ import annotations

import re
import tempfile
import unittest
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parents[1]
SKILLS = RAIZ / "skills"
RECEITAS = (
    "partida-e-contexto",
    "verificacao-rapida",
    "validacao-documental",
    "medicao-de-uso",
)
SCRIPTS_FUTUROS = (
    "scripts/arsenal/revisao.py",
    "scripts/arsenal/seguranca.py",
    "scripts/arsenal/prontidao_deploy.py",
    "scripts/arsenal/scaffold.py",
)
PROIBIDOS = (
    "curl ",
    "wget ",
    "sudo",
    "rm -rf",
    "rm -fr",
    "bash -c",
    "sh -c",
    "python -c",
    "python -m",
    "eval ",
    "chmod ",
    "git push",
    "--no-verify",
    "--force",
    "pip install",
    "pip3 install",
    "npm install",
    "npm i ",
    "yarn add",
    "pnpm add",
)
_CITACAO_SCRIPT = re.compile(r"scripts/[\w./-]+")
_COMANDO = re.compile(
    r"^python (scripts/[\w./-]+\.py)((?: [A-Za-z0-9_./:=@-]+)*)$"
)
_ARGUMENTO = re.compile(r"^(--[a-z][a-z0-9-]*|[A-Za-z0-9][\w./-]*)$")
_NOME = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def _frontmatter(texto: str) -> dict[str, str]:
    if not texto.startswith("---\n"):
        raise ValueError("SKILL.md sem frontmatter")
    partes = texto.split("---\n", 2)
    if len(partes) < 3:
        raise ValueError("frontmatter sem fechamento")
    campos: dict[str, str] = {}
    for linha in partes[1].splitlines():
        if ": " not in linha:
            raise ValueError(f"linha de frontmatter inválida: {linha!r}")
        chave, valor = linha.split(": ", 1)
        chave = chave.strip()
        valor = valor.strip()
        if chave in campos:
            raise ValueError(f"chave de frontmatter duplicada: {chave}")
        if not valor or valor[0] in "\"'[{|>":
            raise ValueError(f"valor de frontmatter inválido: {chave}")
        campos[chave] = valor
    if set(campos) != {"name", "description"}:
        raise ValueError(f"frontmatter fora do contrato: {sorted(campos)}")
    if not _NOME.match(campos["name"]):
        raise ValueError(f"name fora do padrão: {campos['name']!r}")
    return campos


def _comandos(texto: str) -> list[str]:
    """Linhas de blocos cercados; cerca aberta ou linguagem estranha falha."""
    comandos: list[str] = []
    dentro = False
    for linha in texto.splitlines():
        despida = linha.strip()
        if despida.startswith(("```", "~~~")):
            # Só a cerca canônica na coluna zero é bloco de comando;
            # cerca com til, indentada ou com outra linguagem falha
            # fechado em vez de esconder o comando da conferência.
            if dentro:
                if linha != "```":
                    raise ValueError(f"fechamento de bloco inválido: {linha!r}")
                dentro = False
            else:
                if linha != "```bash":
                    raise ValueError(f"bloco de comando fora do padrão: {linha!r}")
                dentro = True
            continue
        if "<pre" in linha.casefold() or "<code" in linha.casefold():
            raise ValueError(f"bloco HTML fora do contrato: {linha!r}")
        if not dentro and re.match(r"^(?: {4}|\t)\S", linha):
            raise ValueError(f"bloco indentado fora do contrato: {linha!r}")
        if dentro and despida:
            comandos.append(despida)
    if dentro:
        raise ValueError("bloco de comando sem fechamento")
    return comandos


def _validar_comando(linha: str, raiz: Path) -> str:
    casamento = _COMANDO.match(linha)
    if not casamento:
        raise ValueError(f"comando fora do padrão da receita: {linha!r}")
    script = casamento.group(1)
    segmentos = script.split("/")
    if any(seg in ("", ".", "..") for seg in segmentos):
        raise ValueError(f"caminho de script não canônico: {script}")
    if script in SCRIPTS_FUTUROS:
        raise ValueError(f"comando de script futuro: {script}")
    caminho = raiz / script
    atual = raiz
    for segmento in segmentos:
        atual = atual / segmento
        if atual.is_symlink():
            raise ValueError(f"script sob link simbólico: {script}")
    if not caminho.is_file():
        raise ValueError(f"script citado não existe como arquivo: {script}")
    for argumento in casamento.group(2).split():
        if not _ARGUMENTO.match(argumento):
            raise ValueError(f"argumento fora do padrão: {argumento!r}")
        if argumento in SCRIPTS_FUTUROS or any(
            seg in (".", "..") for seg in argumento.split("/")
        ):
            raise ValueError(f"argumento fora do padrão: {argumento!r}")
    return script


def _descobrir(skills: Path) -> set[str]:
    """Nomes das receitas presentes; qualquer extra falha fechado."""
    if skills.is_symlink() or not skills.is_dir():
        raise ValueError("skills/ ausente ou link simbólico")
    receitas: set[str] = set()
    for entrada in sorted(skills.iterdir()):
        if entrada.name == "README.md":
            if entrada.is_symlink() or not entrada.is_file():
                raise ValueError("skills/README.md inválido")
            continue
        if entrada.is_symlink() or not entrada.is_dir():
            raise ValueError(f"entrada inesperada em skills/: {entrada.name}")
        conteudo = sorted(p.name for p in entrada.iterdir())
        if conteudo != ["SKILL.md"]:
            raise ValueError(f"receita {entrada.name} com conteúdo {conteudo}")
        if (entrada / "SKILL.md").is_symlink():
            raise ValueError(f"SKILL.md é link simbólico: {entrada.name}")
        receitas.add(entrada.name)
    return receitas


def _normalizado(texto: str) -> str:
    return re.sub(r"\s+", " ", texto.casefold())


class TestSkillsArsenalVTX081(unittest.TestCase):
    def test_descoberta_confere_com_indice_sem_extra(self):
        self.assertEqual(_descobrir(SKILLS), set(RECEITAS))

    def test_receitas_existem_curtas_com_frontmatter(self):
        for nome in RECEITAS:
            caminho = SKILLS / nome / "SKILL.md"
            self.assertTrue(caminho.is_file(), caminho)
            texto = caminho.read_text(encoding="utf-8")
            campos = _frontmatter(texto)
            self.assertEqual(campos.get("name"), nome)
            self.assertGreater(len(campos.get("description", "")), 40)
            self.assertLessEqual(len(texto.splitlines()), 80, nome)
            self.assertLessEqual(len(texto), 3000, nome)
            for linha in texto.splitlines():
                self.assertLessEqual(len(linha), 220, nome)

    def test_todo_script_citado_existe_e_canonico(self):
        for nome in RECEITAS:
            texto = (SKILLS / nome / "SKILL.md").read_text(encoding="utf-8")
            citados = set(_CITACAO_SCRIPT.findall(texto))
            self.assertTrue(citados, nome)
            for script in citados:
                self.assertTrue(script.endswith(".py"), f"{nome}: {script}")
                segmentos = script.split("/")
                self.assertNotIn("..", segmentos, script)
                self.assertNotIn(".", segmentos, script)
                self.assertNotIn("", segmentos, script)
                caminho = RAIZ / script
                atual = RAIZ
                for segmento in segmentos:
                    atual = atual / segmento
                    self.assertFalse(atual.is_symlink(), script)
                self.assertTrue(caminho.is_file(), f"{nome}: {script}")

    def test_comandos_so_python_script_existente(self):
        for nome in RECEITAS:
            texto = (SKILLS / nome / "SKILL.md").read_text(encoding="utf-8")
            comandos = _comandos(texto)
            self.assertTrue(comandos, nome)
            for linha in comandos:
                _validar_comando(linha, RAIZ)
        readme = (SKILLS / "README.md").read_text(encoding="utf-8")
        for linha in _comandos(readme):
            _validar_comando(linha, RAIZ)

    def test_sem_comando_de_script_futuro_nem_proibido(self):
        textos = [
            (SKILLS / nome / "SKILL.md").read_text(encoding="utf-8")
            for nome in RECEITAS
        ]
        textos.append((SKILLS / "README.md").read_text(encoding="utf-8"))
        for texto in textos:
            normalizado = _normalizado(texto)
            for proibido in PROIBIDOS:
                self.assertNotIn(proibido, normalizado)
        for texto in textos[:-1]:
            for futuro in SCRIPTS_FUTUROS:
                self.assertNotIn(futuro, texto)

    def test_readme_lista_receitas_e_pendencias_nomeadas(self):
        texto = (SKILLS / "README.md").read_text(encoding="utf-8")
        for nome in RECEITAS:
            self.assertIn(f"{nome}/SKILL.md", texto)
        for pendencia in ("VTX-078", "VTX-079", "VTX-080", "2027-01-13"):
            self.assertIn(pendencia, texto)
        self.assertIn("VTX-077 foi cancelada", texto)
        self.assertIn("aguardando", texto)

    def test_backlog_mantem_parcial_aguardando_dependencias(self):
        mestre = yaml.safe_load(
            (RAIZ / "backlog/projeto.yaml").read_text(encoding="utf-8")
        )
        tarefa = next(t for t in mestre["tarefas"] if t["id"] == "VTX-081")
        self.assertEqual(tarefa["status"], "aguardando")
        self.assertEqual(tarefa["entregavel"], "skills/")
        self.assertIn("Parcial nomeada", tarefa["notas"])
        diario = yaml.safe_load(
            (RAIZ / "backlog/2026-12-17.yaml").read_text(encoding="utf-8")
        )
        entradas = [t for t in diario["tarefas"] if t["id"] == "VTX-081"]
        self.assertEqual(len(entradas), 1)
        self.assertEqual(entradas[0]["status"], "aguardando")

    def test_regressoes_sinteticas_falham_fechado(self):
        with self.assertRaises(ValueError):
            _frontmatter(
                "---\nname: outro\nname: receita\n"
                "description: descrição sintética longa o bastante aqui.\n---\n"
            )
        with self.assertRaises(ValueError):
            _frontmatter(
                "---\nname: receita\nextra: campo\n"
                "description: descrição sintética longa o bastante aqui.\n---\n"
            )
        for linha in (
            "echo sintético",
            "python scripts/verificar.py --base main; echo sintético",
            "python scripts/../scripts/verificar.py",
            "python scripts/arsenal/revisao.py",
            "python scripts/nao-existe.py",
            "python scripts/verificar.py -x",
            "python scripts/verificar.py a/../../fora",
            "python scripts/verificar.py scripts/arsenal/revisao.py",
        ):
            with self.assertRaises(ValueError, msg=linha):
                _validar_comando(linha, RAIZ)
        with self.assertRaises(ValueError):
            _comandos("```bash\necho sintético\n")
        with self.assertRaises(ValueError):
            _comandos("```sh\necho sintético\n```\n")
        for texto_sintetico in (
            "~~~bash\necho sintético\n~~~\n",
            "  ```bash\n  echo sintético\n  ```\n",
            "<pre>echo sintético</pre>\n",
            "    echo sintético\n",
        ):
            with self.assertRaises(ValueError, msg=texto_sintetico):
                _comandos(texto_sintetico)
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            fora = raiz / "fora"
            fora.mkdir()
            (fora / "sintetico.py").write_text("# sintético\n", encoding="utf-8")
            (raiz / "scripts").mkdir()
            (raiz / "scripts" / "link").symlink_to(fora, target_is_directory=True)
            with self.assertRaises(ValueError):
                _validar_comando("python scripts/link/sintetico.py", raiz)
        with tempfile.TemporaryDirectory() as tmp:
            skills = Path(tmp)
            (skills / "README.md").write_text("# índice\n", encoding="utf-8")
            receita = skills / "receita-sintetica"
            receita.mkdir()
            (receita / "SKILL.md").write_text("# receita\n", encoding="utf-8")
            self.assertEqual(_descobrir(skills), {"receita-sintetica"})
            (receita / "extra.md").write_text("extra\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                _descobrir(skills)


if __name__ == "__main__":
    unittest.main()
