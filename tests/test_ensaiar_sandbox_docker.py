"""VTX-147: testes do ensaio Docker real (executor simulado; CI roda o real)."""
from __future__ import annotations

import os
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import ensaiar_sandbox_docker as ensaio
import sandbox_codigo

DIGEST = "python@sha256:" + "a" * 64


class TestEnsaioSandboxDocker(unittest.TestCase):
    def test_sondas_cobrem_canario_rede_limites_e_privilegios(self):
        sondas = ensaio.montar_sondas(
            Path("/tmp/host/canario.txt"), Path("/tmp/host/outro/segredo.txt")
        )
        self.assertEqual(
            set(sondas),
            {
                "execucao-basica",
                "canario-e-outro-projeto",
                "rede-desligada",
                "escrita-restrita",
                "privilegios-removidos",
                "limites-cgroup",
                "limite-memoria",
                "limite-processos",
                "ambiente-sem-heranca",
                "processos-dispositivos-seccomp",
            },
        )
        self.assertIn("/tmp/host/canario.txt", sondas["canario-e-outro-projeto"])
        self.assertIn("/tmp/host/outro/segredo.txt", sondas["canario-e-outro-projeto"])
        self.assertIn("create_connection", sondas["rede-desligada"])
        self.assertIn("memory.max", sondas["limites-cgroup"])
        self.assertIn("VTX147_CANARIO_AMBIENTE", sondas["ambiente-sem-heranca"])
        self.assertIn("Seccomp", sondas["processos-dispositivos-seccomp"])
        self.assertIn("CapBnd", sondas["processos-dispositivos-seccomp"])
        for codigo in sondas.values():
            compile(codigo, "<sonda>", "exec")  # sonda é Python válido
        compile(
            ensaio.montar_agente_sintetico(Path("/tmp/host/canario.txt")),
            "<agente>",
            "exec",
        )

    def _agente_simulado(self, worktree, imagem, comando, *, timeout_s):
        # Recusas reais do validador; execução simulada escreve o resultado.
        sandbox_agente = ensaio.sandbox_agente
        sandbox_agente.validar_worktree(worktree)
        (Path(worktree) / "resultado.txt").write_text(
            "agente-sintetico-ok\n", encoding="utf-8"
        )
        return 0

    def test_ensaio_aprova_quando_isolamento_se_mantem(self):
        chamadas = []

        def executor(codigo, imagem, *, timeout_s):
            chamadas.append((Path(codigo).name, imagem, timeout_s))
            if Path(codigo).name.startswith("sonda-ambiente"):
                # Canario plantado no host; a sonda real exige ausencia no
                # conteiner, aqui so conferimos que ele foi plantado.
                self.assertEqual(
                    os.environ.get("VTX147_CANARIO_AMBIENTE"),
                    "canario-sintetico-vtx147",
                )
            if imagem == ensaio.DIGEST_AUSENTE:
                raise sandbox_codigo.SandboxError("imagem ausente")
            if "timeout" in Path(codigo).name:
                raise sandbox_codigo.SandboxError("timeout")
            return 0

        resultados = ensaio.executar_ensaio(
            DIGEST,
            executor=executor,
            executor_agente=self._agente_simulado,
            listar_containers=set,
        )
        self.assertTrue(all(aprovado for _, aprovado, _ in resultados), resultados)
        nomes = [nome for nome, _, _ in resultados]
        self.assertIn("timeout-e-remocao", nomes)
        self.assertIn("digest-ausente-falha-fechado", nomes)
        self.assertIn("agente-worktree-descartavel", nomes)
        self.assertIn("agente-worktree-recusas", nomes)
        self.assertTrue(all(imagem == DIGEST for _, imagem, _ in chamadas[:-1]))

    def test_violacao_e_residuo_reprovam(self):
        def executor(codigo, imagem, *, timeout_s):
            if imagem == ensaio.DIGEST_AUSENTE or "timeout" in Path(codigo).name:
                raise sandbox_codigo.SandboxError("esperado")
            return ensaio.VIOLACAO

        resultados = ensaio.executar_ensaio(
            DIGEST,
            executor=executor,
            executor_agente=self._agente_simulado,
            listar_containers=set,
        )
        reprovadas = [nome for nome, aprovado, _ in resultados if not aprovado]
        self.assertIn("canario-e-outro-projeto", reprovadas)
        self.assertIn("rede-desligada", reprovadas)

        residuos = iter([set(), {"abc"}] * 30)
        resultados = ensaio.executar_ensaio(
            DIGEST,
            executor=lambda codigo, imagem, *, timeout_s: (
                (_ for _ in ()).throw(sandbox_codigo.SandboxError("x"))
                if imagem == ensaio.DIGEST_AUSENTE or "timeout" in Path(codigo).name
                else 0
            ),
            executor_agente=self._agente_simulado,
            listar_containers=lambda: next(residuos),
        )
        self.assertFalse(all(aprovado for _, aprovado, _ in resultados))


if __name__ == "__main__":
    unittest.main()
