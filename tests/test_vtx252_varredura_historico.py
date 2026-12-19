"""VTX-252: contrato do workflow de varredura do histórico completo.

Protege o escopo executável entregue pela rota CI: exatamente os quatro
repositórios que faltam, checkout com histórico completo, Gitleaks
fixado na mesma versão já varrida no ``vtx-core``, redaction ligada,
saída sanitizada (só repositório/regra/commit/contagem), permissões
mínimas somente-leitura, disparo apenas manual e nenhuma escrita.
Também protege a honestidade da parcial: a evidência não reivindica
resultado de varredura antes do disparo pós-merge.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parents[1]
WORKFLOW = RAIZ / ".github" / "workflows" / "vtx-252-varredura-historico.yml"
EVIDENCIA = (
    RAIZ
    / "docs"
    / "evidencias"
    / "vtx-252-varredura-historico-ci-2026-12-17.md"
)

REPOSITORIOS = {
    "SamAlencar/vtx-acompanhamento",
    "SamAlencar/plataforma-projetos",
    "SamAlencar/4medco-med-hub",
    "SamAlencar/painel-central",
}

SHA256_GITLEAKS = (
    "551f6fc83ea457d62a0d98237cbad105af8d557003051f41f3e7ca7b3f2470eb"
)


class TestVarreduraHistoricoVtx252(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.texto = WORKFLOW.read_text(encoding="utf-8")
        cls.workflow = yaml.safe_load(cls.texto)
        cls.evidencia = EVIDENCIA.read_text(encoding="utf-8")
        cls.job = cls.workflow["jobs"]["varrer"]

    def test_escopo_exato_dos_quatro_repositorios(self) -> None:
        include = self.job["strategy"]["matrix"]["include"]
        self.assertEqual(
            {item["repositorio"] for item in include}, REPOSITORIOS
        )
        self.assertIs(self.job["strategy"]["fail-fast"], False)

    def test_disparo_somente_manual_e_permissoes_minimas(self) -> None:
        # PyYAML lê a chave ``on`` como True (YAML 1.1).
        gatilhos = self.workflow.get("on", self.workflow.get(True))
        self.assertEqual(set(gatilhos), {"workflow_dispatch"})
        self.assertEqual(self.workflow["permissions"], {"contents": "read"})
        self.assertEqual(self.job["permissions"], {"contents": "read"})
        self.assertNotIn(": write", self.texto)
        self.assertNotIn("secrets.", self.texto)
        self.assertNotIn("upload-artifact", self.texto)

    def test_checkout_historico_completo_sem_credencial(self) -> None:
        checkout = self.job["steps"][0]
        self.assertRegex(
            checkout["uses"], r"^actions/checkout@[0-9a-f]{40}$"
        )
        self.assertIn("# v7.0.1", self.texto)
        self.assertEqual(checkout["with"]["fetch-depth"], 0)
        self.assertIs(checkout["with"]["persist-credentials"], False)
        self.assertEqual(
            checkout["with"]["repository"], "${{ matrix.repositorio }}"
        )

    def test_gitleaks_fixado_verificado_e_com_redaction(self) -> None:
        self.assertIn('GITLEAKS_VERSION: "8.30.1"', self.texto)
        self.assertIn(f'GITLEAKS_SHA256: "{SHA256_GITLEAKS}"', self.texto)
        self.assertIn("sha256sum --check --strict", self.texto)
        self.assertIn("gitleaks\" detect --no-banner --redact", self.texto)
        # Checksum conferido antes de extrair e de executar o scanner.
        self.assertLess(
            self.texto.index("sha256sum --check --strict"),
            self.texto.index("tar -xzf"),
        )
        self.assertLess(
            self.texto.index("tar -xzf"),
            self.texto.index('gitleaks" detect'),
        )

    def test_supressao_controlada_pelo_alvo_nao_esconde_achado(
        self,
    ) -> None:
        # Sem --config o Gitleaks leria (alvo)/.gitleaks.toml ou as
        # variaveis GITLEAKS_CONFIG/GITLEAKS_CONFIG_TOML, o ignore
        # padrao e "." e gitleaks:allow no historico suprime achado:
        # a varredura so vale com regras padrao explicitas fora do
        # alvo, ignore vazio e allow ignorado.
        self.assertIn("useDefault = true", self.texto)
        self.assertIn('config_gitleaks="$RUNNER_TEMP/', self.texto)
        self.assertIn('ignore_gitleaks="$RUNNER_TEMP/', self.texto)
        self.assertIn("--config \"$config_gitleaks\"", self.texto)
        self.assertIn(
            "--gitleaks-ignore-path \"$ignore_gitleaks\"", self.texto
        )
        self.assertIn("--ignore-gitleaks-allow", self.texto)
        self.assertIn(
            "unset GITLEAKS_CONFIG GITLEAKS_CONFIG_TOML", self.texto
        )
        self.assertLess(
            self.texto.index("useDefault = true"),
            self.texto.index('gitleaks" detect'),
        )
        self.assertIn('"$config_gitleaks" "$ignore_gitleaks"', self.texto)
        # Variantes do mesmo mecanismo no patch que o scanner le:
        # .gitattributes binary/-diff, arquivo com NUL, typechange
        # (symlink que vira arquivo) e merge sem diff escondiam a
        # linha; --log-opts repete os padroes sem excluir
        # typechange e forca patch textual/de merge.
        self.assertIn(
            '--log-opts="--full-history --all --diff-filter=uxdb '
            "--diff-merges=separate --text --no-textconv "
            '--no-ext-diff"',
            self.texto,
        )

    def test_saida_sanitizada_sem_valor_de_segredo(self) -> None:
        # O resumo imprime só regra/commit/contagem; os campos sensíveis
        # do relatório bruto nunca são lidos para impressão nem sobem
        # como artefato, e o relatório/log brutos são apagados no job.
        for campo in ('a.get("Secret")', 'a.get("Match")', 'a.get("File")'):
            self.assertNotIn(campo, self.texto)
        self.assertIn('a.get("RuleID"', self.texto)
        self.assertIn('a.get("Commit"', self.texto)
        self.assertIn('rm -f "$relatorio" "$log_bruto"', self.texto)
        self.assertIn("rotacao e decisao A2", self.texto)

    def test_codigo_do_scanner_e_do_resumo_sobrevivem_ao_bash_e(
        self,
    ) -> None:
        # O passo roda com bash -e (shell padrao do GitHub Actions):
        # codigo 1 do scanner (achados) ou 1/2 do sanitizador
        # abortaria o passo antes da saida sanitizada e da limpeza
        # do relatorio/log brutos se a captura fosse um comando
        # solto seguido de codigo=$?. Reproduzido no redisparo de
        # 2026-12-18 (run 50402821878, job do vtx-acompanhamento
        # falhou sem nenhuma linha sanitizada).
        self.assertIn("codigo_gitleaks=0", self.texto)
        self.assertIn("|| codigo_gitleaks=$?", self.texto)
        self.assertIn("codigo_resumo=0", self.texto)
        self.assertIn("|| codigo_resumo=$?", self.texto)
        self.assertNotIn("\n          codigo_gitleaks=$?\n", self.texto)
        self.assertNotIn("\n          codigo_resumo=$?\n", self.texto)
        # Limpeza continua depois da captura e antes do exit final.
        self.assertLess(
            self.texto.index("|| codigo_resumo=$?"),
            self.texto.index('rm -f "$relatorio" "$log_bruto"'),
        )
        self.assertLess(
            self.texto.index('rm -f "$relatorio" "$log_bruto"'),
            self.texto.index('exit "$codigo_resumo"'),
        )
        # Variantes do mesmo mecanismo (revisao do PR #807):
        # mkdir do Gitleaks sem guarda sairia com codigo 1 sem
        # linha sanitizada, como os demais passos de preparacao
        # ele sai com erro nomeado 2; e a limpeza sem guarda
        # abortaria sob bash -e mascarando o codigo do
        # sanitizador (0 ou 2 virariam 1) antes do exit final.
        self.assertIn('mkdir -p "$RUNNER_TEMP/gitleaks" || exit 2', self.texto)
        self.assertIn('if ! rm -f "$relatorio" "$log_bruto"', self.texto)
        self.assertIn(
            "limpeza dos arquivos brutos falhou", self.texto
        )
        bash = shutil.which("bash")
        if bash is None:
            self.skipTest("bash indisponivel para simular o passo")
        for codigo in (0, 1, 2):
            script = (
                "set -uo pipefail\n"
                "codigo_gitleaks=0\n"
                f"(exit {codigo}) || codigo_gitleaks=$?\n"
                "codigo_resumo=0\n"
                f"(exit {codigo}) || codigo_resumo=$?\n"
                'echo "limpeza codigo_gitleaks=$codigo_gitleaks '
                'codigo_resumo=$codigo_resumo"\n'
                'exit "$codigo_resumo"\n'
            )
            resultado = subprocess.run(
                [bash, "-e", "-c", script],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(resultado.returncode, codigo, resultado.stdout)
            self.assertIn(
                f"limpeza codigo_gitleaks={codigo} "
                f"codigo_resumo={codigo}",
                resultado.stdout,
            )
        with tempfile.TemporaryDirectory() as tmp:
            # rm -f sobre diretorio falha: simula a limpeza
            # falhando sem tocar em arquivo real algum.
            alvo_rm = Path(tmp) / "bruto"
            alvo_rm.mkdir()
            for codigo, esperado in ((0, 2), (1, 1), (2, 2)):
                script = (
                    "set -uo pipefail\n"
                    f"codigo_resumo={codigo}\n"
                    f'if ! rm -f "{alvo_rm}" 2>/dev/null; then\n'
                    '  echo "erro da varredura: limpeza dos '
                    'arquivos brutos falhou (sem log bruto)"\n'
                    '  if [ "$codigo_resumo" -eq 0 ]; then\n'
                    "    codigo_resumo=2\n"
                    "  fi\n"
                    "fi\n"
                    'exit "$codigo_resumo"\n'
                )
                resultado = subprocess.run(
                    [bash, "-e", "-c", script],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(
                    resultado.returncode, esperado, resultado.stdout
                )
                self.assertIn(
                    "limpeza dos arquivos brutos falhou",
                    resultado.stdout,
                )

    def test_parcial_nomeada_sem_resultado_reivindicado(self) -> None:
        for termo in (
            "parcial nomeada",
            "não concluída",
            "pós-merge",
            "repositórios de clientes",
            "rotação",
            "A2",
            "nenhuma varredura",
        ):
            self.assertIn(termo, self.evidencia)
        for repo in REPOSITORIOS:
            self.assertIn(repo, self.evidencia)
        self.assertNotIn("VTX-252 concluída", self.evidencia)
        self.assertIsNone(
            re.search(r"achados: 0 nos quatro", self.evidencia)
        )


class TestSanitizadorFailClosedVtx252(unittest.TestCase):
    """Executa o sanitizador embutido no workflow, só com sintético."""

    @classmethod
    def setUpClass(cls) -> None:
        texto = WORKFLOW.read_text(encoding="utf-8")
        bloco = re.search(
            r"python3 - <<'PY'[^\n]*\n(.*?)\n          PY",
            texto,
            re.DOTALL,
        )
        assert bloco is not None
        cls.codigo = "\n".join(
            linha[10:] if linha.startswith(" " * 10) else linha
            for linha in bloco.group(1).splitlines()
        )

    def _rodar(
        self,
        relatorio,
        codigo,
        com_alvo=True,
        repo=None,
        origem="https://github.com/SamAlencar/painel-central",
        omitir=(),
        env_extra=None,
        tamanho_relatorio=None,
    ):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            if com_alvo:
                alvo = raiz / "alvo"
                alvo.mkdir()
                comandos = [
                    ["init", "-q"],
                    ["config", "user.email", "sintetico@example.invalid"],
                    ["config", "user.name", "Sintetico"],
                    ["commit", "-q", "--allow-empty", "-m", "sintetico"],
                ]
                if origem is not None:
                    comandos.append(["remote", "add", "origin", origem])
                for args in comandos:
                    subprocess.run(
                        ["git", "-C", str(alvo), *args],
                        check=True,
                        capture_output=True,
                    )
            caminho = raiz / "relatorio.json"
            if relatorio is not None:
                if "{head}" in relatorio and com_alvo:
                    head = subprocess.run(
                        ["git", "-C", str(raiz / "alvo"), "rev-parse", "HEAD"],
                        check=True,
                        capture_output=True,
                        text=True,
                    ).stdout.strip()
                    relatorio = relatorio.replace("{head}", head)
                caminho.write_text(relatorio, encoding="utf-8")
            if tamanho_relatorio is not None:
                with open(caminho, "ab") as fh:
                    fh.truncate(tamanho_relatorio)
            env = {
                **os.environ,
                "REPOSITORIO_ALVO": repo or "SamAlencar/painel-central",
                "RELATORIO": str(caminho),
                "CODIGO_GITLEAKS": str(codigo),
            }
            env.pop("GITHUB_STEP_SUMMARY", None)
            if env_extra:
                env.update(
                    {
                        chave: valor.replace("{raiz}", str(raiz))
                        for chave, valor in env_extra.items()
                    }
                )
            for chave in omitir:
                env.pop(chave, None)
            return subprocess.run(
                [sys.executable, "-c", self.codigo],
                cwd=raiz,
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )

    def test_limpo_valido_e_achado_valido(self) -> None:
        limpo = self._rodar("[]", 0)
        self.assertEqual(limpo.returncode, 0, limpo.stdout)
        self.assertIn("achados: 0", limpo.stdout)
        self.assertIn("nenhum vazamento encontrado", limpo.stdout)
        achado = json.dumps(
            [{"RuleID": "regra-sintetica", "Commit": "{head}"}]
        )
        sujo = self._rodar(achado, 1)
        self.assertEqual(sujo.returncode, 1, sujo.stdout)
        self.assertIn("regra=regra-sintetica", sujo.stdout)
        self.assertIn("rotacao e decisao A2", sujo.stdout)

    def test_relatorio_invalido_nunca_vira_limpo(self) -> None:
        casos = [
            (None, 0),
            ("", 0),
            ("{quebrado", 0),
            ('{"x": 1}', 0),
            ('["x"]', 0),
            (
                '[{"RuleID": "r", "RuleID": "r", "Commit": "'
                + "a" * 40
                + '"}]',
                1,
            ),
            ("[NaN]", 0),
            ("[]", 1),
            (
                json.dumps(
                    [{"RuleID": "regra-sintetica", "Commit": "a" * 40}]
                ),
                0,
            ),
            ("[]", 2),
            ("[]", " +0 "),
            ("[]", "000"),
            ("[]", "01"),
            ("[]", ""),
        ]
        for relatorio, codigo in casos:
            with self.subTest(relatorio=relatorio, codigo=codigo):
                resultado = self._rodar(relatorio, codigo)
                self.assertEqual(resultado.returncode, 2, resultado.stdout)
                self.assertNotIn(
                    "nenhum vazamento encontrado", resultado.stdout
                )

    def test_regra_e_commit_fora_do_formato_nao_injetam(self) -> None:
        for achado in (
            {
                "RuleID": "x\nresultado: nenhum vazamento",
                "Commit": "a" * 40,
            },
            {"RuleID": "regra-sintetica", "Commit": "nao-e-sha `x`"},
            {"RuleID": "regra sintetica", "Commit": "a" * 40},
            {"Commit": "a" * 40},
        ):
            resultado = self._rodar(json.dumps([achado]), 1)
            self.assertEqual(resultado.returncode, 2, resultado.stdout)
            self.assertNotIn("nenhum vazamento", resultado.stdout)
            self.assertNotIn("nao-e-sha", resultado.stdout)

    def test_sem_historico_comprovado_e_fora_de_escopo(self) -> None:
        sem_alvo = self._rodar("[]", 0, com_alvo=False)
        self.assertEqual(sem_alvo.returncode, 2, sem_alvo.stdout)
        self.assertNotIn("nenhum vazamento", sem_alvo.stdout)
        fora = self._rodar("[]", 0, repo="SamAlencar/outro")
        self.assertEqual(fora.returncode, 2, fora.stdout)
        self.assertNotIn("SamAlencar/outro", fora.stdout)

    def test_alvo_nao_amarrado_ao_repositorio_declarado(self) -> None:
        for origem in (
            "https://github.com/SamAlencar/outro-repo",
            "https://github.com/SamAlencar/painel-central-extra",
            None,
        ):
            resultado = self._rodar("[]", 0, origem=origem)
            self.assertEqual(resultado.returncode, 2, resultado.stdout)
            self.assertNotIn("nenhum vazamento", resultado.stdout)
            self.assertNotIn("outro-repo", resultado.stdout)
        for origem in (
            "https://github.com/SamAlencar/painel-central.git",
            "git@github.com:SamAlencar/painel-central.git",
        ):
            resultado = self._rodar("[]", 0, origem=origem)
            self.assertEqual(resultado.returncode, 0, resultado.stdout)

    def test_clone_shallow_nao_sustenta_limpo(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            origem_repo = raiz / "origem"
            origem_repo.mkdir()
            for args in (
                ["init", "-q"],
                ["config", "user.email", "sintetico@example.invalid"],
                ["config", "user.name", "Sintetico"],
                ["commit", "-q", "--allow-empty", "-m", "um"],
                ["commit", "-q", "--allow-empty", "-m", "dois"],
            ):
                subprocess.run(
                    ["git", "-C", str(origem_repo), *args],
                    check=True,
                    capture_output=True,
                )
            subprocess.run(
                [
                    "git",
                    "clone",
                    "-q",
                    "--depth",
                    "1",
                    f"file://{origem_repo}",
                    str(raiz / "alvo"),
                ],
                check=True,
                capture_output=True,
            )
            subprocess.run(
                [
                    "git",
                    "-C",
                    str(raiz / "alvo"),
                    "remote",
                    "set-url",
                    "origin",
                    "https://github.com/SamAlencar/painel-central",
                ],
                check=True,
                capture_output=True,
            )
            relatorio = raiz / "relatorio.json"
            relatorio.write_text("[]", encoding="utf-8")
            env = {
                **os.environ,
                "REPOSITORIO_ALVO": "SamAlencar/painel-central",
                "RELATORIO": str(relatorio),
                "CODIGO_GITLEAKS": "0",
            }
            env.pop("GITHUB_STEP_SUMMARY", None)
            resultado = subprocess.run(
                [sys.executable, "-c", self.codigo],
                cwd=raiz,
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(resultado.returncode, 2, resultado.stdout)
            self.assertNotIn("nenhum vazamento", resultado.stdout)

    def test_origem_nao_utf8_vira_erro_nomeado(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            alvo = raiz / "alvo"
            alvo.mkdir()
            for args in (
                ["init", "-q"],
                ["config", "user.email", "sintetico@example.invalid"],
                ["config", "user.name", "Sintetico"],
                ["commit", "-q", "--allow-empty", "-m", "sintetico"],
            ):
                subprocess.run(
                    ["git", "-C", str(alvo), *args],
                    check=True,
                    capture_output=True,
                )
            with open(alvo / ".git" / "config", "ab") as fh:
                fh.write(
                    b'[remote "origin"]\n'
                    b"\turl = https://github.com/"
                    b"SamAlencar/painel-central\xff\n"
                )
            relatorio = raiz / "relatorio.json"
            relatorio.write_text("[]", encoding="utf-8")
            env = {
                **os.environ,
                "REPOSITORIO_ALVO": "SamAlencar/painel-central",
                "RELATORIO": str(relatorio),
                "CODIGO_GITLEAKS": "0",
            }
            env.pop("GITHUB_STEP_SUMMARY", None)
            resultado = subprocess.run(
                [sys.executable, "-c", self.codigo],
                cwd=raiz,
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(resultado.returncode, 2, resultado.stdout)
            self.assertNotIn("nenhum vazamento", resultado.stdout)
            self.assertNotIn("Traceback", resultado.stderr)

    def test_achado_fora_do_historico_e_relatorio_gigante(self) -> None:
        # Commit bem formado mas ausente do historico varrido nao e
        # achado atribuivel ao alvo; relatorio acima do teto nao e
        # lido nem vira resultado.
        fora = self._rodar(
            json.dumps(
                [{"RuleID": "regra-sintetica", "Commit": "a" * 40}]
            ),
            1,
        )
        self.assertEqual(fora.returncode, 2, fora.stdout)
        self.assertNotIn("nenhum vazamento", fora.stdout)
        gigante = self._rodar(
            "[]", 0, tamanho_relatorio=64 * 1024 * 1024 + 1
        )
        self.assertEqual(gigante.returncode, 2, gigante.stdout)
        self.assertNotIn("nenhum vazamento", gigante.stdout)
        self.assertNotIn("Traceback", gigante.stderr)

    def test_falha_de_ambiente_vira_erro_nomeado(self) -> None:
        casos = (
            {"omitir": ("REPOSITORIO_ALVO",)},
            {"omitir": ("RELATORIO",)},
            {"omitir": ("CODIGO_GITLEAKS",)},
            {"env_extra": {"PATH": "/nonexistent"}},
            {"env_extra": {"GITHUB_STEP_SUMMARY": "{raiz}"}},
        )
        for kwargs in casos:
            resultado = self._rodar("[]", 0, **kwargs)
            self.assertEqual(resultado.returncode, 2, resultado.stdout)
            self.assertIn("erro da varredura", resultado.stdout)
            self.assertNotIn("nenhum vazamento", resultado.stdout)
            self.assertNotIn("Traceback", resultado.stderr)


WORKFLOW_CLIENTE = (
    RAIZ
    / "templates"
    / "projeto"
    / ".github"
    / "workflows"
    / "varredura-segredos.yml"
)


class TestInclusaoAutomaticaClienteVtx252(unittest.TestCase):
    """Decisao de Samuel (2026-12-19): cliente entra desde a criacao.

    O mecanismo e o workflow gerido pelo vtx-core: nasce no bootstrap
    de qualquer tipo e a sincronizacao o entrega a cliente ja criado,
    sem inventario central nomeando clientes nem token entre
    repositorios. Antes, o esqueleto projeto nao tinha Gitleaks no CI
    e os demais varriam so a ponta (checkout sem historico completo).
    """

    @classmethod
    def setUpClass(cls) -> None:
        cls.texto = WORKFLOW_CLIENTE.read_text(encoding="utf-8")
        cls.workflow = yaml.safe_load(cls.texto)
        cls.job = cls.workflow["jobs"]["varrer"]
        bloco = re.search(
            r"python3 - <<'PY'[^\n]*\n(.*?)\n          PY",
            cls.texto,
            re.DOTALL,
        )
        assert bloco is not None
        cls.codigo = "\n".join(
            linha[10:] if linha.startswith(" " * 10) else linha
            for linha in bloco.group(1).splitlines()
        )

    def test_workflow_e_arquivo_gerido_com_versao_nova(self) -> None:
        sys.path.insert(0, str(RAIZ / "scripts"))
        try:
            from sincronizar_regras import GERIDOS
        finally:
            sys.path.pop(0)
        self.assertIn(
            (
                "templates/projeto/.github/workflows/varredura-segredos.yml",
                ".github/workflows/varredura-segredos.yml",
            ),
            GERIDOS,
        )
        versao = (RAIZ / "templates" / "VERSION").read_text(
            encoding="utf-8"
        ).strip()
        self.assertEqual(versao, "1.1.0")
        changelog = (RAIZ / "templates" / "CHANGELOG.md").read_text(
            encoding="utf-8"
        )
        self.assertIn("conjunto compartilhado 1.1.0 (VTX-252", changelog)
        self.assertIn("varredura-segredos.yml", changelog)

    def test_disparo_desde_a_criacao_e_permissoes_minimas(self) -> None:
        gatilhos = self.workflow.get("on", self.workflow.get(True))
        # push cobre a primeira subida do repositorio novo; sem
        # agendamento (custo de minutos) e sem pull_request de fork.
        self.assertEqual(set(gatilhos), {"push", "workflow_dispatch"})
        self.assertEqual(self.workflow["permissions"], {"contents": "read"})
        self.assertEqual(self.job["permissions"], {"contents": "read"})
        self.assertNotIn(": write", self.texto)
        self.assertNotIn("secrets.", self.texto)
        self.assertNotIn("upload-artifact", self.texto)
        self.assertIn(
            "REPOSITORIO_ALVO: ${{ github.repository }}", self.texto
        )

    def test_historico_completo_fixado_sem_supressao_do_alvo(self) -> None:
        checkout = self.job["steps"][0]
        self.assertRegex(checkout["uses"], r"^actions/checkout@[0-9a-f]{40}$")
        self.assertEqual(checkout["with"]["fetch-depth"], 0)
        self.assertIs(checkout["with"]["persist-credentials"], False)
        self.assertNotIn("repository", checkout["with"])
        self.assertIn('GITLEAKS_VERSION: "8.30.1"', self.texto)
        self.assertIn(f'GITLEAKS_SHA256: "{SHA256_GITLEAKS}"', self.texto)
        self.assertIn("sha256sum --check --strict", self.texto)
        self.assertIn("useDefault = true", self.texto)
        self.assertIn("--ignore-gitleaks-allow", self.texto)
        self.assertIn(
            "unset GITLEAKS_CONFIG GITLEAKS_CONFIG_TOML", self.texto
        )
        self.assertIn(
            '--log-opts="--full-history --all --diff-filter=uxdb '
            "--diff-merges=separate --text --no-textconv "
            '--no-ext-diff"',
            self.texto,
        )
        for campo in ('a.get("Secret")', 'a.get("Match")', 'a.get("File")'):
            self.assertNotIn(campo, self.texto)
        self.assertIn("|| codigo_gitleaks=$?", self.texto)
        self.assertIn("|| codigo_resumo=$?", self.texto)
        self.assertIn('rm -f "$relatorio" "$log_bruto"', self.texto)

    def test_bootstrap_e_sincronizacao_entregam_o_workflow(self) -> None:
        fonte = WORKFLOW_CLIENTE.read_bytes()
        with tempfile.TemporaryDirectory() as tmp:
            # Cliente ja criado: a sincronizacao entrega o arquivo.
            dest = Path(tmp) / "cliente-existente"
            dest.mkdir()
            r = subprocess.run(
                [
                    sys.executable,
                    str(RAIZ / "scripts" / "sincronizar_regras.py"),
                    str(dest),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(r.returncode, 0, r.stderr)
            entregue = dest / ".github" / "workflows" / "varredura-segredos.yml"
            self.assertEqual(entregue.read_bytes(), fonte)
            # Cliente novo: o bootstrap de um tipo sem o esqueleto
            # projeto tambem nasce com ele, via arquivo gerido.
            novo = Path(tmp) / "cliente-novo"
            r = subprocess.run(
                [
                    "bash",
                    str(RAIZ / "scripts" / "bootstrap_projeto.sh"),
                    "--tipo",
                    "web",
                    "demo",
                    str(novo),
                ],
                cwd=RAIZ,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(r.returncode, 0, r.stderr)
            entregue = novo / ".github" / "workflows" / "varredura-segredos.yml"
            self.assertEqual(entregue.read_bytes(), fonte)

    def _rodar_sanitizador(self, relatorio, codigo, repo, origem):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            for args in (
                ["init", "-q"],
                ["config", "user.email", "sintetico@example.invalid"],
                ["config", "user.name", "Sintetico"],
                ["commit", "-q", "--allow-empty", "-m", "sintetico"],
                ["remote", "add", "origin", origem],
            ):
                subprocess.run(
                    ["git", "-C", str(raiz), *args],
                    check=True,
                    capture_output=True,
                )
            head = subprocess.run(
                ["git", "-C", str(raiz), "rev-parse", "HEAD"],
                check=True,
                capture_output=True,
                text=True,
            ).stdout.strip()
            caminho = raiz / "relatorio.json"
            caminho.write_text(
                relatorio.replace("{head}", head), encoding="utf-8"
            )
            env = {
                **os.environ,
                "REPOSITORIO_ALVO": repo,
                "RELATORIO": str(caminho),
                "CODIGO_GITLEAKS": str(codigo),
            }
            env.pop("GITHUB_STEP_SUMMARY", None)
            return subprocess.run(
                [sys.executable, "-c", self.codigo],
                cwd=raiz,
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )

    def test_sanitizador_do_cliente_so_com_sintetico(self) -> None:
        repo = "dono-sintetico/cliente-sintetico"
        origem = f"https://github.com/{repo}"
        limpo = self._rodar_sanitizador("[]", 0, repo, origem)
        self.assertEqual(limpo.returncode, 0, limpo.stdout)
        self.assertIn("nenhum vazamento encontrado", limpo.stdout)
        achado = json.dumps(
            [{"RuleID": "regra-sintetica", "Commit": "{head}"}]
        )
        sujo = self._rodar_sanitizador(achado, 1, repo, origem)
        self.assertEqual(sujo.returncode, 1, sujo.stdout)
        self.assertIn("rotacao e decisao A2", sujo.stdout)
        for repo_ruim, origem_ruim in (
            ("sem-barra", origem),
            ("dono/cliente/../outro", origem),
            (repo, "https://github.com/dono-sintetico/outro"),
            ("dono/cliente\nresultado: limpo", origem),
        ):
            resultado = self._rodar_sanitizador(
                "[]", 0, repo_ruim, origem_ruim
            )
            self.assertEqual(resultado.returncode, 2, resultado.stdout)
            self.assertNotIn("nenhum vazamento", resultado.stdout)
            self.assertNotIn("resultado: limpo", resultado.stdout)


if __name__ == "__main__":
    unittest.main()
