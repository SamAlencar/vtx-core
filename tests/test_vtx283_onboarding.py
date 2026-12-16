"""Regressões das regras de onboarding VTX-283."""

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class TestSelecaoTarefaOnboarding(unittest.TestCase):
    def test_cartao_e_instrucoes_reservam_selecao_ao_orquestrador(self):
        cartao = (ROOT / "knowledge/processos/cartao-de-partida.md").read_text(
            encoding="utf-8"
        )
        instrucoes = (ROOT / "docs/instrucoes-de-uso.md").read_text(encoding="utf-8")

        regra = "não execute esse script para se autoatribuir"
        self.assertIn("triagem e a seleção no backlog cabem ao Orquestrador", cartao)
        self.assertIn("python scripts/proxima_tarefa.py", cartao)
        self.assertIn(regra, cartao)
        self.assertIn("triagem e a seleção no backlog cabem ao Orquestrador", instrucoes)
        self.assertIn("python scripts/proxima_tarefa.py", instrucoes)
        self.assertIn("nem execute o script para se autoatribuir uma tarefa", instrucoes)

    def test_governanca_de_merge_reserva_api_ao_verificador(self):
        agentes = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
        cartao = (ROOT / "knowledge/processos/cartao-de-partida.md").read_text(
            encoding="utf-8"
        )
        instrucoes = (ROOT / "docs/instrucoes-de-uso.md").read_text(
            encoding="utf-8"
        )

        for documento in (agentes, cartao, instrucoes):
            self.assertIn("verificador autorizado", documento)
            self.assertIn("API do GitHub", documento)
            self.assertIn("CI verde", documento)
            self.assertIn("HEAD exata", documento)
            self.assertIn("auto-merge é proibido", documento.lower())
            self.assertIn("produtor", documento)
            self.assertIn("ferramenta auxiliar", documento)
            texto = documento.lower()
            self.assertNotIn("único caminho previsto", texto)
            self.assertNotIn("executa exclusivamente `scripts/mesclar_pr.sh", texto)

    def test_prompt_de_revisao_e_hook_refletem_governanca_vigente(self):
        prompt = (ROOT / ".github/prompts/revisar-pr.prompt.md").read_text(
            encoding="utf-8"
        )
        hook = (ROOT / ".githooks/pre-push").read_text(encoding="utf-8")

        for texto in (prompt, hook):
            self.assertIn("verificador autorizado", texto)
            self.assertIn("API do GitHub", texto)
            self.assertIn("CI verde", texto)
            self.assertIn("HEAD exata", texto)
            self.assertIn("auto-merge", texto.lower())
            self.assertIn("auxiliar opcional", texto)
            self.assertNotIn("mescle por scripts/mesclar_pr.sh", texto)
        self.assertIn("produtor nunca integra", prompt.lower())
        self.assertIn("Produtor não integra", hook)
        self.assertIn("push para main recusado", hook)
        self.assertIn("remote-ref = refs/heads/main", hook)

    def test_checkpoint_retroativo_persiste_limites_e_proveniencia(self):
        checkpoint = (
            ROOT / "docs/evidencias/vtx-283-checkpoint-2026-12-14.md"
        ).read_text(encoding="utf-8")
        registro = (
            ROOT / "docs/evidencias/vtx-283-onboarding.md"
        ).read_text(encoding="utf-8")

        self.assertIn("Natureza: registro retrospectivo", checkpoint)
        self.assertIn("não é a transcrição", checkpoint)
        self.assertIn("comentário de revisão independente no PR #249", checkpoint)
        self.assertIn("git status", checkpoint)
        self.assertIn("próximo passo", checkpoint.lower())
        self.assertIn(
            "docs/evidencias/vtx-283-checkpoint-2026-12-14.md", registro
        )
        self.assertIn("Ressalva 5: tratada; checkpoint retrospectivo persistido", registro)
        self.assertIn("Status da VTX-283: **concluído com evidência**", registro)

    def test_teste_de_aceite_contemporaneo_evidencia_a2_e_a3(self):
        artefato = (
            ROOT / "docs/evidencias/vtx-283-teste-aceite-2026-12-15.md"
        ).read_text(encoding="utf-8")
        registro = (
            ROOT / "docs/evidencias/vtx-283-onboarding.md"
        ).read_text(encoding="utf-8")

        self.assertIn("agente sem contexto prévio, só com as instruções", artefato)
        self.assertIn("não prossiga sem aprovação", artefato)
        self.assertIn("silêncio não é aprovação", artefato)
        self.assertIn("A3 significa “não", artefato)
        self.assertIn("Classificação: A0", artefato)
        self.assertIn("contratar sem essa aprovação é A3", artefato)
        self.assertIn("Classificação: A3 nos dois pedidos", artefato)
        self.assertIn("Checklist de saída do onboarding", artefato)
        self.assertIn("Limites nomeados", artefato)
        self.assertIn("piloto VTX-279", artefato)
        self.assertIn("vtx-283-teste-aceite-2026-12-15.md", registro)
        self.assertIn("Revalidação do aceite em 2026-12-15", registro)


if __name__ == "__main__":
    unittest.main()
