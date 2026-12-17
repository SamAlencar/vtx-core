"""VTX-147: contrato documental do perfil Docker sandbox (não prova escape real)."""
from __future__ import annotations

import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "knowledge/seguranca/sandbox-codigo-ia.md"
PROJETO = ROOT / "backlog/projeto.yaml"


class TestSandboxCodigoIA(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.texto = DOC.read_text(encoding="utf-8")
        cls.backlog = yaml.safe_load(PROJETO.read_text(encoding="utf-8"))

    def test_dependencias_internas_concluidas(self):
        tarefas = {item["id"]: item for item in self.backlog["tarefas"]}
        self.assertEqual(tarefas["VTX-020"]["status"], "concluído")
        self.assertEqual(tarefas["VTX-109"]["status"], "concluído")
        self.assertEqual(tarefas["VTX-147"]["depende_de"], ["VTX-020", "VTX-109"])

    def test_perfil_de_codigo_exige_isolamento_e_limites(self):
        for opcao in (
            "--pull=never", "--network=none", "--read-only", "--cap-drop=ALL",
            "--security-opt=no-new-privileges:true", "--pids-limit=64",
            "--memory=256m", "--memory-swap=256m", "--shm-size=16m",
            "--cpus=1", "--user=65532:65532",
            "--tmpfs /tmp:rw,noexec,nosuid,nodev,size=16m,mode=1777", "readonly",
            "timeout --signal=TERM --kill-after=5s 30s", "@sha256:",
        ):
            self.assertIn(opcao, self.texto)

    def test_perfil_nao_monta_recursos_host_proibidos(self):
        bloco = self.texto.split("## 3. Código gerado: scratch isolado", 1)[1].split(
            "## 4. Execução dos próprios agentes", 1
        )[0]
        comando = bloco.split("```bash", 1)[1].split("```", 1)[0]
        for proibido in ("--privileged", "--network=host", "/var/run/docker.sock"):
            self.assertNotIn(proibido, comando)
        self.assertIn('src="$SANDBOX_DIR",dst=/workspace,readonly', comando)
        self.assertNotIn('src="$HOME"', comando)
        self.assertNotIn('src="/"', comando)
        self.assertIn("somente o arquivo", bloco.lower().replace("**", ""))
        # .env* e ~/.ssh são citados como exclusões documentais, não mounts.

    def test_documento_fica_fora_do_roteamento_com_justificativa(self):
        import json

        rota = json.loads((ROOT / "knowledge/roteamento.json").read_text(encoding="utf-8"))
        exclusoes = {item["caminho"]: item["motivo"] for item in rota["fora_roteamento"]}
        self.assertIn("knowledge/seguranca/sandbox-codigo-ia.md", exclusoes)
        self.assertTrue(exclusoes["knowledge/seguranca/sandbox-codigo-ia.md"].strip())

    def test_limites_e_pendencias_nao_sao_apresentados_como_aceite_real(self):
        self.assertIn("não foram forçadas/ensaiadas", self.texto)
        self.assertIn("verificação estática", self.texto)
        # Ensaio real existe no CI, mas as pendências seguem nomeadas.
        self.assertIn("vtx-147-ensaio-sandbox.yml", self.texto)
        self.assertIn("ensaiar_sandbox_docker.py", self.texto)
        self.assertIn("imagem aprovada para uso operacional", self.texto)
        self.assertIn("VTX-147 permanece em andamento", self.texto)
        self.assertIn("worktree descartável", self.texto)


    def test_perfil_agente_isola_worktree_e_restringe_acessos(self):
        bloco = self.texto.split(
            "## 4. Execução dos próprios agentes de desenvolvimento", 1
        )[1].split("## 5. Testes e evidência", 1)[0]
        for requisito in (
            "worktree descartável",
            "Montar apenas esse diretório como workspace",
            "Não incluir",
            ".env*",
            "~/.ssh",
            "tokens",
            "/var/run/docker.sock",
            "Rede desligada por padrão",
            "usuário não root",
            "rootfs somente leitura",
            "workspace da tarefa como único mount gravável",
            "capabilities removidas",
            "no-new-privileges",
        ):
            with self.subTest(requisito=requisito):
                self.assertIn(requisito, bloco)

    def test_perfil_agente_tem_runner_sem_fingir_imposicao_no_editor(self):
        bloco = self.texto.split(
            "## 4. Execução dos próprios agentes de desenvolvimento", 1
        )[1].split("## 5. Testes e evidência", 1)[0]
        # Mecanismo executável e ensaiado com agente sintético no CI...
        self.assertIn("scripts/sandbox_agente.py", bloco)
        self.assertIn("agente sintético", bloco)
        self.assertIn("único mount gravável", bloco)
        # ...sem fingir imposição no runtime dos editores nem agente real.
        self.assertIn("não foram forçadas/ensaiadas", bloco)
        self.assertIn("VTX-279", bloco)
        self.assertIn("imagem aprovada para o host", bloco)
        self.assertIn("não recebe credenciais Git", bloco)
        self.assertIn("Não montar", bloco)


if __name__ == "__main__":
    unittest.main()
