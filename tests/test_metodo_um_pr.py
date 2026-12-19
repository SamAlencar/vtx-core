"""Método de integração da VTX (decisão do Samuel em 2026-12-19).

Produção em paralelo, integração sequencial: pacotes inteiros prontos
sem abrir PR e só 1 PR aberto por vez por repositório. A fonte
canônica é o SOP entre agentes (§4.1); a entrada do núcleo e os
templates que os projetos herdam carregam a mesma regra, sem divergir.
"""

import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]

TRECHOS = (
    "1 PR aberto por vez",
    "sem abrir PR",
    "revisão independente",
    "CI verde na HEAD exata",
    "Exceção só com decisão do Samuel",
    "tarefas concluídas com evidência por hora",
    "O orquestrador controla a vaga do PR",
    "sem abrir PR por conta própria",
    "Sem agente controlador separado",
    "acumula os papéis em sequência registrando a troca",
    "PR automático do Dependabot fica fora da vaga de produção",
    "integração sequencial do orquestrador",
    "um por vez entre pacotes",
    "segurança fura a fila",
    "pode abrir múltiplos PRs caso um não defase o outro",
    "conjuntos de arquivos disjuntos",
    "nenhum arquivo compartilhado",
    "nenhuma dependência de conteúdo entre eles",
    "na dúvida, 1 PR por vez",
    "declara a disjunção ao abrir",
)

SUPERFICIES = (
    "AGENTS.md",
    "templates/projeto/AGENTS.md",
    "templates/projeto/.github/copilot-instructions.md",
    "templates/api/AGENTS.md",
    "templates/site/AGENTS.md",
    "templates/web-next/AGENTS.md",
    "templates/app-expo/AGENTS.md",
)


class TestMetodoUmPr(unittest.TestCase):
    def test_sop_e_fonte_canonica_do_metodo(self):
        sop = (RAIZ / "knowledge/processos/fluxo-entre-agentes.md").read_text(
            encoding="utf-8"
        )
        self.assertIn("### 4.1 Método de integração: 1 PR por vez", sop)
        self.assertIn("decisão do Samuel em 2026-12-19", sop)
        for trecho in (
            "Produção em paralelo, nos bastidores",
            "Só 1 PR de produção aberto por vez por repositório",
            "O próximo abre em seguida",
            "PR travado não fura a fila",
            "Transição",
            "tarefas concluídas com evidência",
            "Quem controla a vaga do PR",
            "pronto para a vaga",
            "não um agente controlador separado",
            "avisa o",
            "libera a vaga",
            "acumula os papéis em",
            "registrando a troca de papel",
            "Dependabot fora da vaga, integração sequencial",
            "fora da vaga de produção",
            "integração sequencial do orquestrador",
            "um PR automático é revisado e mesclado por vez",
            "segurança fura a fila de integração",
            "Múltiplos PRs só se um não defasar o outro",
            "conjuntos de",
            "arquivos disjuntos",
            "nenhum arquivo compartilhado entre eles",
            "registro de frequência",
            "nenhuma dependência de conteúdo entre os",
            "Na",
            "dúvida, 1 PR por vez",
            "declara a disjunção ao abrir",
        ):
            self.assertIn(trecho, sop)

    def test_entradas_e_templates_carregam_a_mesma_regra(self):
        for caminho in SUPERFICIES:
            texto = (RAIZ / caminho).read_text(encoding="utf-8")
            for trecho in TRECHOS:
                self.assertIn(trecho, texto, f"{caminho} sem {trecho!r}")

    def test_scrumban_aponta_para_o_metodo(self):
        texto = (
            RAIZ / "knowledge/processos/scrum-kanban-agentes.md"
        ).read_text(encoding="utf-8")
        self.assertIn("método 1 PR por vez com produção em paralelo", texto)
        self.assertIn("fluxo-entre-agentes.md", texto)


if __name__ == "__main__":
    unittest.main()
