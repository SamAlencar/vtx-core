import subprocess
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))

from validar_memoria import validar_arquivo, validar_checkpoint, validar_memoria


class TestContratoMemoria(unittest.TestCase):
    hoje = date(2026, 12, 13)

    def _arquivo(self, texto):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / "contexto-ativo.md"
        path.write_text(texto, encoding="utf-8")
        return path

    def test_metadados_validos(self):
        path = self._arquivo(
            "# Memória\n\n## Controle de validade\n"
            "- Responsável: líder técnico\n- Revisado em: 2026-12-01\n"
            "- Validade (dias): 180\n"
        )
        self.assertEqual(validar_arquivo(path, self.hoje), [])

    def test_campo_ausente_e_placeholder_sao_rejeitados(self):
        path = self._arquivo(
            "# Memória\n\n## Controle de validade\n"
            "- Responsável: <papel>\n- Revisado em: 2026-12-01\n"
            "- Validade (dias): 180\n"
        )
        erros = validar_arquivo(path, self.hoje)
        self.assertTrue(any("placeholder" in e for e in erros))
        ausente = self._arquivo(
            "# Memória\n- Responsável: líder\n- Revisado em: 2026-12-01\n"
        )
        self.assertTrue(any("Validade" in e for e in validar_arquivo(ausente, self.hoje)))

    def test_data_invalida_e_vencimento(self):
        invalida = self._arquivo(
            "# Memória\n- Responsável: líder\n- Revisado em: 2026-13-01\n"
            "- Validade (dias): 180\n"
        )
        self.assertTrue(any("inválida" in e for e in validar_arquivo(invalida, self.hoje)))
        vencida = self._arquivo(
            "# Memória\n- Responsável: líder\n- Revisado em: 2025-01-01\n"
            "- Validade (dias): 30\n"
        )
        self.assertTrue(any("vencida" in e for e in validar_arquivo(vencida, self.hoje)))

    def test_placeholder_atualizado_em_rejeitado(self):
        path = self._arquivo(
            "# Contexto ativo\n- Responsável: líder\n"
            "- Revisado em: 2026-12-01\n- Validade (dias): 180\n"
            "- Atualizado em: AAAA-MM-DD\n"
        )
        self.assertTrue(any("placeholder de data" in e for e in validar_memoria(path, self.hoje)))

    def test_placeholder_permitido_somente_em_modelo(self):
        path = RAIZ / "knowledge/templates/memoria-projeto/contexto-ativo.md"
        self.assertEqual(validar_arquivo(path, self.hoje, permitir_modelo=True), [])
        self.assertTrue(validar_arquivo(path, self.hoje, permitir_modelo=False))

    def test_todos_os_modelos_tem_metadados(self):
        pasta = RAIZ / "knowledge/templates/memoria-projeto"
        self.assertEqual(validar_memoria(pasta, self.hoje, permitir_modelo=True), [])

    def test_bootstrap_materializa_metadados_e_valida(self):
        with tempfile.TemporaryDirectory() as tmp:
            destino = Path(tmp) / "projeto"
            resultado = subprocess.run(
                ["bash", str(RAIZ / "scripts/bootstrap_projeto.sh"), "demo", str(destino)],
                cwd=RAIZ, capture_output=True, text=True, check=False,
            )
            self.assertEqual(resultado.returncode, 0, resultado.stdout + resultado.stderr)
            memoria = destino / "docs/memoria"
            self.assertEqual(validar_memoria(memoria), [])
            contexto = (memoria / "contexto-ativo.md").read_text(encoding="utf-8")
            self.assertIn("- Estado: inativo", contexto)
            self.assertIn("- Próximo passo exato:", contexto)
            self.assertIn("- Não repetir:", contexto)
            self.assertEqual(validar_checkpoint(memoria / "contexto-ativo.md"), [])
            for arquivo in memoria.glob("*.md"):
                texto = arquivo.read_text(encoding="utf-8")
                self.assertNotIn("- Responsável: <", texto)
                self.assertNotIn("- Revisado em: AAAA-MM-DD", texto)
                self.assertNotIn("- Atualizado em: AAAA-MM-DD", texto)
                self.assertNotIn("- Data: AAAA-MM-DD", texto)
                self.assertNotIn("- Desde: AAAA-MM-DD", texto)
                self.assertIn("- Validade (dias): 180", texto)

    def test_checkpoint_ativo_exige_campos_de_handoff(self):
        path = self._arquivo(
            "# Contexto ativo\n- Estado: ativo\n"
            "- Incremento / tarefa: VTX-272\n"
            "- Objetivo atual: validar retomada\n"
            "- Feito com evidência: tests/test_validar_memoria.py\n"
            "- Próximo passo exato: executar CI e revisar a HEAD\n"
            "- Não repetir: não presumir uso real sem evidência\n"
            "- Bloqueios: nenhum\n- Atualizado em: 2026-12-13\n"
        )
        self.assertEqual(validar_checkpoint(path), [])

    def test_checkpoint_ativo_incompleto_e_rejeitado(self):
        path = self._arquivo(
            "# Contexto ativo\n- Estado: ativo\n"
            "- Incremento / tarefa: VTX-272\n"
            "- Objetivo atual: <uma frase>\n"
            "- Atualizado em: 2026-12-13\n"
        )
        erros = validar_checkpoint(path)
        self.assertTrue(any("Objetivo atual" in erro for erro in erros))
        self.assertTrue(any("placeholder" in erro for erro in erros))

    def test_checkpoint_gerado_retomado_em_processo_independente(self):
        with tempfile.TemporaryDirectory() as tmp:
            destino = Path(tmp) / "projeto"
            criado = subprocess.run(
                ["bash", str(RAIZ / "scripts/bootstrap_projeto.sh"), "demo", str(destino)],
                cwd=RAIZ, capture_output=True, text=True, check=False,
            )
            self.assertEqual(criado.returncode, 0, criado.stdout + criado.stderr)
            checkpoint = destino / "docs/memoria/contexto-ativo.md"
            checkpoint.write_text(
                "# Contexto ativo\n"
                "- Responsável: agente técnico\n"
                "- Revisado em: 2026-12-13\n"
                "- Validade (dias): 180\n"
                "- Estado: ativo\n"
                "- Incremento / tarefa: DEMO-01\n"
                "- Objetivo atual: concluir validação de contrato\n"
                "- Feito com evidência: src/ e tests/ criados no commit abc1234\n"
                "- Próximo passo exato: executar pytest e corrigir falhas\n"
                "- Não repetir: reinstalação já concluída, dependências no lockfile\n"
                "- Bloqueios: nenhum\n"
                "- Atualizado em: 2026-12-13\n",
                encoding="utf-8",
            )
            retomada = subprocess.run(
                [sys.executable, str(RAIZ / "scripts/validar_memoria.py"),
                 "--checkpoint", str(checkpoint)],
                cwd=destino, capture_output=True, text=True, check=False,
            )
            self.assertEqual(retomada.returncode, 0, retomada.stdout + retomada.stderr)
            self.assertIn("checkpoint ok", retomada.stdout)
            self.assertIn("Próximo passo: executar pytest e corrigir falhas", retomada.stdout)




class TestCheckpointRejeicoes(unittest.TestCase):
    def _arquivo(self, texto):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / "contexto-ativo.md"
        path.write_text(texto, encoding="utf-8")
        return path

    def test_estado_duplicado_e_rejeitado(self):
        path = self._arquivo(
            "# Contexto ativo\n- Estado: ativo\n- Estado: inativo\n"
        )
        self.assertTrue(any("exatamente um Estado" in e for e in validar_checkpoint(path)))

    def test_atualizado_em_no_futuro_e_rejeitado(self):
        path = self._arquivo(
            "# Contexto ativo\n- Estado: ativo\n"
            "- Incremento / tarefa: VTX-272\n"
            "- Objetivo atual: validar retomada\n"
            "- Feito com evidência: tests/test_validar_memoria.py\n"
            "- Próximo passo exato: executar CI\n"
            "- Não repetir: presumir uso real\n"
            "- Bloqueios: nenhum\n- Atualizado em: 2999-01-01\n"
        )
        self.assertTrue(any("futuro" in e for e in validar_checkpoint(path)))

if __name__ == "__main__":
    unittest.main()
