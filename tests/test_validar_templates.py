"""VTX-301: contratos condicionais nos documentos do template de projeto."""

import re
import subprocess
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import yaml
from scripts.validar_templates import validar

RAIZ = Path(__file__).resolve().parents[1]
BOOTSTRAP = RAIZ / "scripts/bootstrap_projeto.sh"
DOCUMENTOS = {
    "arquitetura": "docs/arquitetura.md",
    "plano": "docs/plano.md",
    "runbook": "docs/runbook.md",
    "suporte": "docs/suporte.md",
    "encerramento": "docs/checklist-encerramento.md",
    "instrucoes": "docs/instrucoes-template.md",
}


def gerar_projeto(destino: Path, tipo: str = "python") -> str:
    resultado = subprocess.run(
        ["bash", str(BOOTSTRAP), "--tipo", tipo, "demo", str(destino)],
        cwd=RAIZ,
        capture_output=True,
        text=True,
        check=False,
    )
    if resultado.returncode:
        raise AssertionError(resultado.stdout + resultado.stderr)
    return resultado.stdout


def promover_perfil_cliente_alto(destino: Path) -> None:
    perfil = {"tipo_projeto": "cliente", "risco": "alto", "etapa": "operacao"}
    (destino / "docs/perfil-projeto.yaml").write_text(
        yaml.safe_dump(perfil, allow_unicode=True, sort_keys=False),
        encoding="utf-8",
    )
    padrao = re.compile(r"(<!--\s*vtx-contract\s*\n)(.*?)(\n-->)", re.DOTALL)
    for nome, relativo in DOCUMENTOS.items():
        caminho = destino / relativo
        if not caminho.is_file():
            continue
        texto = caminho.read_text(encoding="utf-8")
        correspondencias = list(padrao.finditer(texto))
        if len(correspondencias) != 1:
            raise AssertionError(f"{relativo}: esperado exatamente um bloco vtx-contract")
        contrato = yaml.safe_load(correspondencias[0].group(2))
        contrato.update(perfil)
        if nome in {"runbook", "suporte", "encerramento"}:
            contrato["aplicabilidade"] = "aplicavel"
            contrato.pop("justificativa", None)
        if nome in {"arquitetura", "runbook"}:
            contrato["gate"] = "Revisão de segurança antes da operação."
        bloco = (
            correspondencias[0].group(1)
            + yaml.safe_dump(contrato, allow_unicode=True, sort_keys=False).rstrip()
            + correspondencias[0].group(3)
        )
        texto = padrao.sub(lambda _: bloco, texto, count=1)
        caminho.write_text(texto, encoding="utf-8")


class TestValidarTemplates(unittest.TestCase):
    def test_bootstrap_python_so_conclui_apos_validar_contratos(self):
        with TemporaryDirectory() as tmp:
            projeto = Path(tmp) / "python"
            saida = gerar_projeto(projeto)
            self.assertIn("Contratos válidos:", saida)
            self.assertTrue((projeto / "docs/perfil-projeto.yaml").is_file())
            self.assertEqual(validar(projeto), [])

    def test_dois_perfis_gerados_recebem_contratos_condicionais(self):
        with TemporaryDirectory() as tmp:
            simples = Path(tmp) / "interno"
            gerar_projeto(simples)
            self.assertEqual(validar(simples), [])

            cliente = Path(tmp) / "cliente"
            gerar_projeto(cliente)
            promover_perfil_cliente_alto(cliente)
            self.assertEqual(validar(cliente), [])

    def test_perfil_cliente_alto_operacao_recebe_contratos_nos_cinco_esqueletos(self):
        for tipo in ("python", "api", "site", "web", "app-expo"):
            with self.subTest(tipo=tipo), TemporaryDirectory() as tmp:
                projeto = Path(tmp) / tipo
                gerar_projeto(projeto, tipo)
                promover_perfil_cliente_alto(projeto)
                self.assertTrue((projeto / DOCUMENTOS["suporte"]).is_file())
                self.assertEqual(validar(projeto), [])

    def test_ausencia_fisica_de_condicionais_e_permitida_no_perfil_interno(self):
        with TemporaryDirectory() as tmp:
            projeto = Path(tmp) / "interno"
            gerar_projeto(projeto)
            (projeto / DOCUMENTOS["runbook"]).unlink()
            (projeto / DOCUMENTOS["suporte"]).unlink()
            self.assertEqual(validar(projeto), [])

    def test_runbook_ausente_e_erro_quando_risco_alto_ou_operacao(self):
        for perfil in (
            {"tipo_projeto": "interno", "risco": "alto", "etapa": "planejamento"},
            {"tipo_projeto": "interno", "risco": "baixo", "etapa": "operacao"},
        ):
            with self.subTest(perfil=perfil), TemporaryDirectory() as tmp:
                projeto = Path(tmp) / "interno"
                gerar_projeto(projeto)
                (projeto / "docs/perfil-projeto.yaml").write_text(
                    yaml.safe_dump(perfil, allow_unicode=True, sort_keys=False),
                    encoding="utf-8",
                )
                (projeto / DOCUMENTOS["runbook"]).unlink()
                erros = validar(projeto)
                self.assertTrue(
                    any("runbook.md" in erro and "obrigatório ausente" in erro for erro in erros),
                    erros,
                )

    def test_suporte_ausente_e_erro_para_perfil_cliente(self):
        with TemporaryDirectory() as tmp:
            projeto = Path(tmp) / "cliente"
            gerar_projeto(projeto)
            perfil = {"tipo_projeto": "cliente", "risco": "baixo", "etapa": "planejamento"}
            (projeto / "docs/perfil-projeto.yaml").write_text(
                yaml.safe_dump(perfil, allow_unicode=True, sort_keys=False),
                encoding="utf-8",
            )
            (projeto / DOCUMENTOS["suporte"]).unlink()
            erros = validar(projeto)
            self.assertTrue(
                any("suporte.md" in erro and "obrigatório ausente" in erro for erro in erros),
                erros,
            )

    def test_nao_aplicavel_exige_justificativa(self):
        with TemporaryDirectory() as tmp:
            projeto = Path(tmp) / "interno"
            gerar_projeto(projeto)
            suporte = projeto / "docs/suporte.md"
            texto = suporte.read_text(encoding="utf-8")
            texto = "\n".join(
                linha for linha in texto.splitlines()
                if not linha.startswith("justificativa:")
            )
            suporte.write_text(texto, encoding="utf-8")
            erros = validar(projeto)
            self.assertTrue(any("justificativa" in erro for erro in erros), erros)

    def test_documento_condicional_nao_pode_ser_omitido_quando_obrigatorio(self):
        with TemporaryDirectory() as tmp:
            projeto = Path(tmp) / "cliente"
            gerar_projeto(projeto)
            perfil = {
                "tipo_projeto": "cliente",
                "risco": "baixo",
                "etapa": "planejamento",
            }
            (projeto / "docs/perfil-projeto.yaml").write_text(
                yaml.safe_dump(perfil, allow_unicode=True, sort_keys=False),
                encoding="utf-8",
            )
            erros = validar(projeto)
            self.assertTrue(
                any("suporte.md" in erro and "deve ser aplicável" in erro for erro in erros),
                erros,
            )

    def test_risco_alto_exige_gate_de_seguranca(self):
        with TemporaryDirectory() as tmp:
            projeto = Path(tmp) / "cliente"
            gerar_projeto(projeto)
            promover_perfil_cliente_alto(projeto)
            arquitetura = projeto / "docs/arquitetura.md"
            texto = arquitetura.read_text(encoding="utf-8").replace(
                "gate: Revisão de segurança antes da operação.",
                "gate: Revisão técnica antes da operação.",
            )
            arquitetura.write_text(texto, encoding="utf-8")
            erros = validar(projeto)
            self.assertTrue(
                any("revisão de segurança" in erro for erro in erros),
                erros,
            )

    def test_contratos_nos_tres_esqueletos_web_gerados(self):
        for tipo in ("api", "site", "web"):
            with self.subTest(tipo=tipo), TemporaryDirectory() as tmp:
                projeto = Path(tmp) / tipo
                saida = gerar_projeto(projeto, tipo)
                self.assertIn("Contratos válidos:", saida)
                self.assertEqual(validar(projeto), [])

                # O runbook passa a ser obrigatório quando o risco é alto,
                # inclusive nos esqueletos especializados.
                perfil = {
                    "tipo_projeto": "interno",
                    "risco": "alto",
                    "etapa": "planejamento",
                }
                (projeto / "docs/perfil-projeto.yaml").write_text(
                    yaml.safe_dump(perfil, allow_unicode=True, sort_keys=False),
                    encoding="utf-8",
                )
                (projeto / "docs/runbook.md").unlink()
                erros = validar(projeto)
                self.assertTrue(
                    any(
                        "runbook.md" in erro and "documento obrigatório ausente" in erro
                        for erro in erros
                    ),
                    erros,
                )

    def test_documentos_condicionais_ausentes_sao_rejeitados_nos_cinco_esqueletos(self):
        cenarios = (
            (
                "risco alto",
                {"tipo_projeto": "interno", "risco": "alto", "etapa": "planejamento"},
                "docs/runbook.md",
            ),
            (
                "etapa de operação",
                {"tipo_projeto": "interno", "risco": "baixo", "etapa": "operacao"},
                "docs/runbook.md",
            ),
            (
                "projeto cliente",
                {"tipo_projeto": "cliente", "risco": "baixo", "etapa": "planejamento"},
                "docs/suporte.md",
            ),
        )
        for tipo in ("python", "api", "site", "web", "app-expo"):
            with self.subTest(tipo=tipo), TemporaryDirectory() as tmp:
                projeto = Path(tmp) / tipo
                gerar_projeto(projeto, tipo)
                perfil_path = projeto / "docs/perfil-projeto.yaml"
                perfil_original = perfil_path.read_text(encoding="utf-8")
                documentos_originais = {
                    relativo: (
                        (projeto / relativo).read_text(encoding="utf-8")
                        if (projeto / relativo).is_file()
                        else None
                    )
                    for _, _, relativo in cenarios
                }

                for nome, perfil, relativo in cenarios:
                    with self.subTest(tipo=tipo, cenario=nome):
                        perfil_path.write_text(
                            yaml.safe_dump(perfil, allow_unicode=True, sort_keys=False),
                            encoding="utf-8",
                        )
                        caminho = projeto / relativo
                        caminho.unlink(missing_ok=True)
                        erros = validar(projeto)
                        esperado = f"{relativo}: documento obrigatório ausente"
                        self.assertIn(esperado, erros, erros)

                        original = documentos_originais[relativo]
                        if original is not None:
                            caminho.write_text(original, encoding="utf-8")
                        else:
                            caminho.unlink(missing_ok=True)

                perfil_path.write_text(perfil_original, encoding="utf-8")

    def test_bloco_condicional_ausente_e_rejeitado_nos_cinco_esqueletos(self):
        for tipo in ("python", "api", "site", "web", "app-expo"):
            with self.subTest(tipo=tipo), TemporaryDirectory() as tmp:
                projeto = Path(tmp) / tipo
                gerar_projeto(projeto, tipo)
                runbook = projeto / "docs/runbook.md"
                conteudo = runbook.read_text(encoding="utf-8")
                inicio = conteudo.find("<!-- vtx-contract")
                self.assertNotEqual(inicio, -1, "runbook gerado sem bloco de contrato")
                fim = conteudo.find("-->", inicio)
                self.assertNotEqual(fim, -1, "bloco de contrato sem fechamento")
                runbook.write_text(
                    conteudo[:inicio] + conteudo[fim + len("-->"):],
                    encoding="utf-8",
                )
                erros = validar(projeto)
                self.assertIn(
                    "docs/runbook.md: deve conter exatamente um bloco vtx-contract",
                    erros,
                    erros,
                )

    def test_campo_obrigatorio_ausente_e_apontado_por_documento(self):
        for campo in ("responsavel", "evidencia", "gate"):
            with self.subTest(campo=campo), TemporaryDirectory() as tmp:
                projeto = Path(tmp) / "interno"
                gerar_projeto(projeto)
                arquitetura = projeto / "docs/arquitetura.md"
                texto = "\n".join(
                    linha
                    for linha in arquitetura.read_text(encoding="utf-8").splitlines()
                    if not linha.startswith(f"{campo}:")
                )
                arquitetura.write_text(texto, encoding="utf-8")
                erros = validar(projeto)
                self.assertIn(
                    f"docs/arquitetura.md: campo obrigatório ausente: {campo}",
                    erros,
                    erros,
                )

    def test_contrato_divergente_do_perfil_e_apontado(self):
        with TemporaryDirectory() as tmp:
            projeto = Path(tmp) / "interno"
            gerar_projeto(projeto)
            plano = projeto / "docs/plano.md"
            texto = plano.read_text(encoding="utf-8").replace(
                "risco: baixo", "risco: alto", 1
            )
            plano.write_text(texto, encoding="utf-8")
            erros = validar(projeto)
            self.assertIn(
                "docs/plano.md: risco diverge de docs/perfil-projeto.yaml",
                erros,
                erros,
            )

    def test_aplicabilidade_invalida_e_nao_aplicavel_em_obrigatorio(self):
        with TemporaryDirectory() as tmp:
            projeto = Path(tmp) / "interno"
            gerar_projeto(projeto)
            arquitetura = projeto / "docs/arquitetura.md"
            original = arquitetura.read_text(encoding="utf-8")

            arquitetura.write_text(
                original.replace("aplicabilidade: aplicavel", "aplicabilidade: talvez", 1),
                encoding="utf-8",
            )
            erros = validar(projeto)
            self.assertTrue(
                any("aplicabilidade deve ser" in erro for erro in erros), erros
            )

            arquitetura.write_text(
                original.replace(
                    "aplicabilidade: aplicavel", "aplicabilidade: nao_aplicavel", 1
                ),
                encoding="utf-8",
            )
            erros = validar(projeto)
            self.assertTrue(
                any("deve ser aplicável neste perfil" in erro for erro in erros),
                erros,
            )

    def test_justificativa_curta_rejeitada_e_valida_aceita(self):
        with TemporaryDirectory() as tmp:
            projeto = Path(tmp) / "interno"
            gerar_projeto(projeto)
            # Perfil interno gerado: runbook/suporte nao_aplicavel com
            # justificativa objetiva válida são aceitos sem erros.
            self.assertEqual(validar(projeto), [])

            suporte = projeto / "docs/suporte.md"
            linhas = [
                "justificativa: nao precisa."
                if linha.startswith("justificativa:")
                else linha
                for linha in suporte.read_text(encoding="utf-8").splitlines()
            ]
            suporte.write_text("\n".join(linhas), encoding="utf-8")
            erros = validar(projeto)
            self.assertTrue(
                any("justificativa objetiva" in erro for erro in erros), erros
            )

    def test_perfil_ausente_ou_invalido_e_apontado(self):
        with TemporaryDirectory() as tmp:
            projeto = Path(tmp) / "interno"
            gerar_projeto(projeto)
            perfil = projeto / "docs/perfil-projeto.yaml"

            perfil.unlink()
            self.assertEqual(
                validar(projeto), ["docs/perfil-projeto.yaml: perfil ausente"]
            )

            perfil.write_text(
                "tipo_projeto: parceiro\nrisco: baixo\netapa: planejamento\n",
                encoding="utf-8",
            )
            erros = validar(projeto)
            self.assertTrue(
                any("tipo_projeto deve ser um de" in erro for erro in erros), erros
            )

    def test_bloco_duplicado_e_documento_obrigatorio_ausente(self):
        with TemporaryDirectory() as tmp:
            projeto = Path(tmp) / "interno"
            gerar_projeto(projeto)
            plano = projeto / "docs/plano.md"
            texto = plano.read_text(encoding="utf-8")
            inicio = texto.find("<!-- vtx-contract")
            fim = texto.find("-->", inicio) + len("-->")
            plano.write_text(texto + "\n" + texto[inicio:fim] + "\n", encoding="utf-8")
            erros = validar(projeto)
            self.assertIn(
                "docs/plano.md: deve conter exatamente um bloco vtx-contract",
                erros,
                erros,
            )

            (projeto / "docs/arquitetura.md").unlink()
            erros = validar(projeto)
            self.assertIn(
                "docs/arquitetura.md: documento obrigatório ausente", erros, erros
            )


if __name__ == "__main__":
    unittest.main()
