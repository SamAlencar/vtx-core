"""VTX-300 lote 66: endurecimento fail-closed do validador do catálogo.

Sondagem adversarial sintética reproduziu lacunas no aceite da VTX-300
(documentos sem metadados, referências e revisão vencida identificados):
``revisado_em`` no futuro ou em formato não canônico, intervalo de
revisão absurdo, registro completo sem referências verificáveis e
documentos fora da descoberta (``INDEX.md``/``ROADMAP.md`` em
subdiretório, extensão ``.MD``/``.markdown``) passavam sem achado.
Os 10 registros bloqueados (6 exclusões de escopo da matriz do lote 36
e 4 de tarefas não concluídas) seguem intactos; nenhuma promoção.
"""

import copy
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from validar_catalogo import validar_documentos

EVIDENCIA = (
    ROOT
    / "docs/evidencias/vtx-300-lote-66-endurecimento-validador-2026-12-17.md"
)
HOJE = date(2026, 12, 17)
BLOQUEADOS = (
    "knowledge/engenharia/bim/versionamento-ifc.md",
    "knowledge/engenharia/ia/funcoes-de-dominio.md",
    "knowledge/ferramentas/avaliacoes/graphify.md",
    "knowledge/ferramentas/piloto-trail-code.md",
    "knowledge/projetos-internos/plataforma-acompanhamento.md",
    "knowledge/tecnologia/competencias-especializadas.md",
    "knowledge/operacao/backup-e-restauracao.md",
    "knowledge/seguranca/sandbox-codigo-ia.md",
    "knowledge/operacao/contas-de-servico.md",
    "knowledge/engenharia/golden-paths.md",
)
BASE = {
    "caminho": "knowledge/a.md",
    "tipo": "guia",
    "maturidade": "experimental",
    "proprietario": "agente-orquestrador",
    "revisado_em": "2026-12-16",
    "revisar_em_dias": 30,
    "evidencia": "origem e teste sintéticos",
    "referencias": ["knowledge/INDEX.md"],
}


def validar(registros, arquivos=("knowledge/a.md", "knowledge/INDEX.md"), setup=None):
    with tempfile.TemporaryDirectory() as tmp:
        raiz = Path(tmp)
        for arquivo in arquivos:
            destino = raiz / arquivo
            destino.parent.mkdir(parents=True, exist_ok=True)
            destino.write_text("# sintético\n", encoding="utf-8")
        if setup is not None:
            setup(raiz)
        return validar_documentos(
            {"documentos": registros}, root=raiz, hoje=HOJE
        )


def registro(**mudancas):
    item = copy.deepcopy(BASE)
    item.update(mudancas)
    return item


class TestVtx300Lote66(unittest.TestCase):
    def test_registro_valido_e_limites_aceitos(self):
        self.assertEqual(validar([registro()]), [])
        # Revisado hoje e intervalo anual são os limites válidos.
        self.assertEqual(
            validar([registro(revisado_em="2026-12-17", revisar_em_dias=365)]),
            [],
        )
        # Índice e roadmap da raiz seguem estruturais, sem registro.
        self.assertEqual(
            validar(
                [registro()],
                arquivos=(
                    "knowledge/a.md",
                    "knowledge/INDEX.md",
                    "knowledge/ROADMAP.md",
                ),
            ),
            [],
        )

    def test_revisado_em_futuro_ou_nao_canonico_recusado(self):
        for valor in ("2026-12-18", "2999-01-01"):
            erros = validar([registro(revisado_em=valor)])
            self.assertTrue(
                any("revisado_em no futuro" in erro for erro in erros), valor
            )
        for valor in ("20261216", "2026-W51-3", "16/12/2026", "2026-2-6"):
            erros = validar([registro(revisado_em=valor)])
            self.assertTrue(
                any("revisado_em inválido" in erro for erro in erros), valor
            )

    def test_intervalo_absurdo_recusado_sem_estourar(self):
        for valor in (366, 36500, 10**9, 0, -30, True):
            erros = validar([registro(revisar_em_dias=valor)])
            self.assertTrue(
                any("revisar_em_dias inválido" in erro for erro in erros),
                valor,
            )

    def test_registro_completo_sem_referencias_recusado(self):
        for mudanca in ({"referencias": []},):
            erros = validar([registro(**mudanca)])
            self.assertTrue(
                any(
                    "registro completo sem referências" in erro
                    for erro in erros
                )
            )
        sem_campo = registro()
        del sem_campo["referencias"]
        erros = validar([sem_campo])
        self.assertTrue(
            any("registro completo sem referências" in erro for erro in erros)
        )

    def test_documento_fora_da_descoberta_identificado(self):
        for arquivo in (
            "knowledge/sub/INDEX.md",
            "knowledge/sub/ROADMAP.md",
            "knowledge/b.MD",
            "knowledge/c.markdown",
            "knowledge/d.mdx",
            "knowledge/e.mdown",
        ):
            erros = validar(
                [registro()],
                arquivos=("knowledge/a.md", "knowledge/INDEX.md", arquivo)
            )
            self.assertTrue(
                any(
                    f"{arquivo}: sem registro de metadados" in erro
                    for erro in erros
                ),
                arquivo,
            )

    def test_referencia_ao_proprio_documento_recusada(self):
        for referencia in ("knowledge/a.md", "./knowledge/a.md"):
            erros = validar([registro(referencias=[referencia])])
            self.assertTrue(
                any(
                    "referência ao próprio documento" in erro
                    for erro in erros
                ),
                referencia,
            )

    def test_link_simbolico_na_knowledge_recusado(self):
        def quebrado(raiz):
            (raiz / "knowledge/a.md").unlink()
            (raiz / "knowledge/a.md").symlink_to("nao-existe.md")

        def para_diretorio(raiz):
            (raiz / "knowledge/a.md").unlink()
            (raiz / "knowledge/alvo").mkdir()
            (raiz / "knowledge/a.md").symlink_to("alvo")

        def para_fora(raiz):
            (raiz / "knowledge/a.md").unlink()
            (raiz / "knowledge/a.md").symlink_to("/etc/hostname")

        def subdiretorio(raiz):
            fora = raiz / "fora"
            fora.mkdir()
            (fora / "oculto.md").write_text("# sintético\n", encoding="utf-8")
            (raiz / "knowledge/linkdir").symlink_to(
                fora, target_is_directory=True
            )

        for setup in (quebrado, para_diretorio, para_fora, subdiretorio):
            erros = validar([registro()], setup=setup)
            self.assertTrue(
                any("link simbólico na knowledge" in erro for erro in erros),
                setup.__name__,
            )

    def test_catalogo_atual_e_bloqueados_intactos(self):
        catalogo = yaml.safe_load(
            (ROOT / "knowledge/catalogo.yaml").read_text(encoding="utf-8")
        )
        documentos = catalogo["documentos"]
        pendentes = [x for x in documentos if x.get("curadoria") == "pendente"]
        completos = [x for x in documentos if x.get("curadoria") != "pendente"]
        self.assertEqual(
            (len(documentos), len(completos), len(pendentes)), (144, 134, 10)
        )
        self.assertEqual(
            {x["caminho"] for x in pendentes}, set(BLOQUEADOS)
        )
        # O endurecimento não reprova nenhum registro vigente.
        self.assertEqual(validar_documentos(catalogo, hoje=HOJE), [])
        mestre = yaml.safe_load(
            (ROOT / "backlog/projeto.yaml").read_text(encoding="utf-8")
        )
        tarefas = {t["id"]: t for t in mestre["tarefas"]}
        self.assertEqual(tarefas["VTX-300"]["status"], "em andamento")
        for tarefa in ("VTX-251", "VTX-147", "VTX-292", "VTX-285"):
            self.assertNotEqual(tarefas[tarefa]["status"], "concluído")
        diario = yaml.safe_load(
            (ROOT / "backlog/2026-12-17.yaml").read_text(encoding="utf-8")
        )
        entradas = [t for t in diario["tarefas"] if t["id"] == "VTX-300"]
        self.assertEqual(len(entradas), 1)
        self.assertEqual(entradas[0]["status"], "em andamento")
        self.assertIn("Lote 66", entradas[0]["notas"])
        texto = EVIDENCIA.read_text(encoding="utf-8")
        for trecho in (
            "144 registros, 134 completos, 10 pendentes, 0 sem registro",
            "VTX-300 segue **parcial/em andamento**",
            "Declaração de reuso",
            "Produtor não mescla",
        ):
            self.assertIn(trecho, texto)
        indice = (ROOT / "knowledge/INDEX.md").read_text(encoding="utf-8")
        self.assertIn("lote 66", indice)
        self.assertIn(
            "vtx-300-lote-66-endurecimento-validador-2026-12-17.md", indice
        )


if __name__ == "__main__":
    unittest.main()
