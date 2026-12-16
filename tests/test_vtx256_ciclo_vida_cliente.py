"""VTX-256: ciclo de vida do cliente nos quatro esqueletos gerados.

Aceite do mestre: cliente gerado recebe os documentos e o checklist cobre
acessos, dados e código. O suporte registra canal e SLA, a manutenção
técnica tem tipos e rotina preventiva, e o encerramento é fail-closed para
perfil cliente no validador de contratos.
"""

import subprocess
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import yaml
from scripts.validar_templates import validar

RAIZ = Path(__file__).resolve().parents[1]
BOOTSTRAP = RAIZ / "scripts/bootstrap_projeto.sh"
ESQUELETOS = {
    "python": "projeto",
    "api": "api",
    "site": "site",
    "web": "web-next",
}


def gerar_projeto(destino: Path, tipo: str) -> None:
    resultado = subprocess.run(
        ["bash", str(BOOTSTRAP), "--tipo", tipo, "demo", str(destino)],
        cwd=RAIZ,
        capture_output=True,
        text=True,
        check=False,
    )
    if resultado.returncode:
        raise AssertionError(resultado.stdout + resultado.stderr)


class TestCicloVidaCliente(unittest.TestCase):
    def test_suporte_registra_canal_sla_severidade_e_manutencao(self):
        for diretorio in ESQUELETOS.values():
            with self.subTest(esqueleto=diretorio):
                suporte = (
                    RAIZ / "templates" / diretorio / "docs/suporte.md"
                ).read_text(encoding="utf-8")
                for trecho in (
                    "Canal oficial único de suporte",
                    "Tempo de primeira resposta por severidade",
                    "Horas de manutenção incluídas",
                    "não presumir cobertura",
                    "SEV1",
                    "SEV2",
                    "SEV3",
                    "Corretiva",
                    "Adaptativa",
                    "Perfectiva",
                    "Preventiva",
                    "restauração ensaiada",
                    "checklist-encerramento.md",
                ):
                    self.assertIn(trecho, suporte)

    def test_checklist_cobre_acessos_dados_e_codigo(self):
        for diretorio in ESQUELETOS.values():
            with self.subTest(esqueleto=diretorio):
                checklist = (
                    RAIZ / "templates" / diretorio / "docs/checklist-encerramento.md"
                ).read_text(encoding="utf-8")
                for trecho in (
                    "## 2. Dados",
                    "## 3. Código",
                    "## 4. Acessos",
                    "Exportação entregue",
                    "confirmados pelo cliente",
                    "Repositório transferido",
                    "histórico",
                    "Acessos ao repositório",
                    "Domínio, DNS e certificados",
                    "Contas de serviço",
                    "Segredos que a equipe conhecia rotacionados",
                    "N/A",
                    "justificativa objetiva",
                    "não mantém acesso",
                ):
                    self.assertIn(trecho, checklist)
                # A ordem segura é parte do aceite: exportar e transferir
                # antes de revogar.
                self.assertLess(
                    checklist.index("## 2. Dados"), checklist.index("## 4. Acessos")
                )
                self.assertLess(
                    checklist.index("## 3. Código"), checklist.index("## 4. Acessos")
                )

    def test_cliente_gerado_recebe_os_documentos_nos_quatro_tipos(self):
        for tipo in ESQUELETOS:
            with self.subTest(tipo=tipo), TemporaryDirectory() as tmp:
                projeto = Path(tmp) / tipo
                gerar_projeto(projeto, tipo)
                self.assertTrue((projeto / "docs/suporte.md").is_file())
                self.assertTrue((projeto / "docs/checklist-encerramento.md").is_file())
                self.assertEqual(validar(projeto), [])

    def test_checklist_ausente_e_erro_para_perfil_cliente(self):
        with TemporaryDirectory() as tmp:
            projeto = Path(tmp) / "cliente"
            gerar_projeto(projeto, "python")
            perfil = {
                "tipo_projeto": "cliente",
                "risco": "baixo",
                "etapa": "planejamento",
            }
            (projeto / "docs/perfil-projeto.yaml").write_text(
                yaml.safe_dump(perfil, allow_unicode=True, sort_keys=False),
                encoding="utf-8",
            )
            (projeto / "docs/checklist-encerramento.md").unlink()
            erros = validar(projeto)
            self.assertTrue(
                any(
                    "checklist-encerramento.md" in erro
                    and "obrigatório ausente" in erro
                    for erro in erros
                ),
                erros,
            )


    def test_suporte_ausente_e_erro_para_perfil_cliente(self):
        # O aceite exige os dois documentos no cliente gerado: sem o
        # suporte (canal e SLA), o validador falha fechado, como já
        # fazia sem o checklist de encerramento.
        with TemporaryDirectory() as tmp:
            projeto = Path(tmp) / "cliente"
            gerar_projeto(projeto, "python")
            perfil = {
                "tipo_projeto": "cliente",
                "risco": "baixo",
                "etapa": "planejamento",
            }
            (projeto / "docs/perfil-projeto.yaml").write_text(
                yaml.safe_dump(perfil, allow_unicode=True, sort_keys=False),
                encoding="utf-8",
            )
            (projeto / "docs/suporte.md").unlink()
            erros = validar(projeto)
            self.assertTrue(
                any(
                    "suporte.md" in erro and "obrigatório ausente" in erro
                    for erro in erros
                ),
                erros,
            )


if __name__ == "__main__":
    unittest.main()
