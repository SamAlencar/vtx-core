"""VTX-187: manifesto da migração da documentação de med-hub/plataforma.

Garante que todo arquivo legado em projects/med-hub e
projects/plataforma-projetos (fora os README-ponteiro) está classificado no
manifesto, que os ponteiros citam o repositório do produto e o manifesto, e
que a evidência nomeia o bloqueio (destino privado). Documento novo no legado
sem classificação faz o teste falhar.
"""
from __future__ import annotations

import unittest
from collections import Counter
from copy import deepcopy
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parents[1]
MANIFESTO = RAIZ / "docs/evidencias/vtx-187-manifesto.yaml"
EVIDENCIA = RAIZ / "docs/evidencias/vtx-187-migracao-documentacao-2026-12-17.md"
LEGADO = ("projects/med-hub", "projects/plataforma-projetos")
PONTEIROS = {"projects/med-hub/README.md", "projects/plataforma-projetos/README.md"}
CLASSES = {
    "interno-aguardando-destino-privado",
    "publicavel-ja-migrado",
    "descartar-na-migracao",
}


class TestVtx187Migracao(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.manifesto = yaml.safe_load(MANIFESTO.read_text(encoding="utf-8"))
        cls.arquivos = cls.manifesto["arquivos"]

    def test_manifesto_cobre_todo_o_legado(self):
        origens = {a["origem"] for a in self.arquivos}
        self.assertEqual(len(origens), len(self.arquivos), "origem repetida")
        for pasta in LEGADO:
            for path in sorted((RAIZ / pasta).rglob("*")):
                if not path.is_file():
                    continue
                rel = path.relative_to(RAIZ).as_posix()
                if rel in PONTEIROS:
                    continue
                self.assertIn(rel, origens, f"{rel} fora do manifesto VTX-187")

    def test_classificacoes_e_destinos(self):
        for item in self.arquivos:
            with self.subTest(origem=item["origem"]):
                self.assertIn(item["classificacao"], CLASSES)
                self.assertEqual(len(item["blob_sha"]), 40)
                self.assertGreaterEqual(item["bytes"], 0)
                if item["classificacao"] == "descartar-na-migracao":
                    self.assertIsNone(item["destino"])
                else:
                    self.assertTrue(item["destino"])


    def _assert_manifesto_fail_closed(self, arquivos):
        classes = Counter(item["classificacao"] for item in arquivos)
        self.assertEqual(
            classes,
            Counter({
                "interno-aguardando-destino-privado": 23,
                "publicavel-ja-migrado": 1,
                "descartar-na-migracao": 3,
            }),
        )
        internos_por_repo = Counter(
            item["repositorio"]
            for item in arquivos
            if item["classificacao"] == "interno-aguardando-destino-privado"
        )
        self.assertEqual(
            internos_por_repo,
            Counter({
                "SamAlencar/4medco-med-hub": 12,
                "SamAlencar/plataforma-projetos": 11,
            }),
        )
        internos = {
            (
                item["repositorio"],
                item["origem"],
                item["destino"],
                item["blob_sha"],
                item["bytes"],
            )
            for item in arquivos
            if item["classificacao"] == "interno-aguardando-destino-privado"
        }
        self.assertEqual(len(internos), 23)
        self.assertEqual(
            internos,
            {
            ("SamAlencar/4medco-med-hub", "projects/med-hub/conhecimento/pesquisa-dominio.md", "conhecimento/pesquisa-dominio.md", "02ef968361d5d8badcbbbd5c5ce0afc47c01fa3c", 11594),
            ("SamAlencar/4medco-med-hub", "projects/med-hub/docs/adr/0001-refazer-do-zero.md", "docs/adr/0001-refazer-do-zero.md", "bec05ded3d8572f4f8bc5b6d88bde7afc8ccd266", 3589),
            ("SamAlencar/4medco-med-hub", "projects/med-hub/docs/adr/0002-supabase-nuvem-gratuito.md", "docs/adr/0002-supabase-nuvem-gratuito.md", "ab4a0aeaa7c5be3534e96d3346a7c136f1728391", 2172),
            ("SamAlencar/4medco-med-hub", "projects/med-hub/docs/adr/0003-chat-first-3-mcps.md", "docs/adr/0003-chat-first-3-mcps.md", "df2d557e01b1070673612b641d7ca4de01497fe5", 2251),
            ("SamAlencar/4medco-med-hub", "projects/med-hub/docs/adr/0004-seguro-cobrado-pela-corretora.md", "docs/adr/0004-seguro-cobrado-pela-corretora.md", "867afa09c0541fbb045544c6a5090e87a50dc635", 1437),
            ("SamAlencar/4medco-med-hub", "projects/med-hub/docs/adr/diagramas/0001-refazer-do-zero.html", "docs/adr/diagramas/0001-refazer-do-zero.html", "3b6ee0c4186999bc4b3cd9219858f3a53cbc5e57", 5480),
            ("SamAlencar/4medco-med-hub", "projects/med-hub/docs/adr/diagramas/0002-supabase-nuvem-gratuito.html", "docs/adr/diagramas/0002-supabase-nuvem-gratuito.html", "ab44222e0e964dbf786e8d4ae24f7441a123fea6", 4870),
            ("SamAlencar/4medco-med-hub", "projects/med-hub/docs/adr/diagramas/0003-chat-first-3-mcps.html", "docs/adr/diagramas/0003-chat-first-3-mcps.html", "e1017f63cdc2a1d540067cffa127c411c9563b3b", 6273),
            ("SamAlencar/4medco-med-hub", "projects/med-hub/docs/adr/diagramas/0004-seguro-cobrado-pela-corretora.html", "docs/adr/diagramas/0004-seguro-cobrado-pela-corretora.html", "a5bfd4bad6d666a4ba37516c44dfed3c67043bb8", 4216),
            ("SamAlencar/4medco-med-hub", "projects/med-hub/docs/adr/diagramas/README.md", "docs/adr/diagramas/README.md", "f1a45e9e0a74f3dbe3d10397c9ce1109d1f652e4", 741),
            ("SamAlencar/4medco-med-hub", "projects/med-hub/docs/plano.md", "docs/plano.md", "fb2878e08ff92bfc220d12d755670362052a29c9", 5869),
            ("SamAlencar/4medco-med-hub", "projects/med-hub/docs/produto/PRD.md", "docs/produto/PRD.md", "4be6d5575b88e1377444477dcc517b3f7084cf45", 26490),
            ("SamAlencar/plataforma-projetos", "projects/plataforma-projetos/conhecimento/bim-ifc.md", "conhecimento/bim-ifc.md", "0320f35f7317fc8f8713e3287fc12caa52eda5d6", 17033),
            ("SamAlencar/plataforma-projetos", "projects/plataforma-projetos/conhecimento/tekto-ferramentas.md", "conhecimento/tekto-ferramentas.md", "fe3730dc326325cbc8e1610fcab52e6b9316d7f3", 8358),
            ("SamAlencar/plataforma-projetos", "projects/plataforma-projetos/docs/lacunas-vtx.md", "docs/lacunas-vtx.md", "e408dd911005989cda7d10666399e988f74637cf", 4089),
            ("SamAlencar/plataforma-projetos", "projects/plataforma-projetos/docs/poc/objetos-ifc.md", "docs/poc/objetos-ifc.md", "7e3117740de289e97432da22eb6ed323e2e8acc2", 7154),
            ("SamAlencar/plataforma-projetos", "projects/plataforma-projetos/docs/produto/PRD.md", "docs/produto/PRD.md", "b6f2ccbb79f1c7928785e40f13fd8a66d9da72a5", 10754),
            ("SamAlencar/plataforma-projetos", "projects/plataforma-projetos/docs/retrospectivas/2026-12-16-piloto-vtx051.md", "docs/retrospectivas/2026-12-16-piloto-vtx051.md", "c4464e9748ab03c5e312a51e48652027e47a7355", 4915),
            ("SamAlencar/plataforma-projetos", "projects/plataforma-projetos/ficha.md", "ficha.md", "9bda8ff0d8ba5399d8a3753458bb419316b79e5b", 2154),
            ("SamAlencar/plataforma-projetos", "projects/plataforma-projetos/docs/juridico/README.md", "docs/juridico/README.md", "7dbaaec0aadd8f302f8906f34b34ae91ef7763b4", 1968),
            ("SamAlencar/plataforma-projetos", "projects/plataforma-projetos/docs/juridico/termos-de-uso.md", "docs/juridico/termos-de-uso.md", "e8d800feddcd05be64d7f68a7be52e7139e676f8", 5312),
            ("SamAlencar/plataforma-projetos", "projects/plataforma-projetos/docs/juridico/politica-de-privacidade.md", "docs/juridico/politica-de-privacidade.md", "af82a01d74754a451ae14cfd66009e6c06fd7c7b", 5647),
            ("SamAlencar/plataforma-projetos", "projects/plataforma-projetos/docs/juridico/mapa-de-dados.md", "docs/juridico/mapa-de-dados.md", "3df0b5ce2a7ae02afdea70cf78f11cd15baef900", 8070),
            },
        )
        publicaveis = {
            (
                item["repositorio"],
                item["origem"],
                item["destino"],
                item["blob_sha"],
                item["bytes"],
            )
            for item in arquivos
            if item["classificacao"] == "publicavel-ja-migrado"
        }
        self.assertEqual(
            publicaveis,
            {
                (
                    "SamAlencar/plataforma-projetos",
                    "projects/plataforma-projetos/conexoes.yaml",
                    "conexoes.yaml",
                    "8d5fb75e5d3e09bff2a5637e177d909c9ef31b39",
                    63,
                )
            },
        )
        descartados = {
            (
                item["repositorio"],
                item["origem"],
                item["destino"],
                item["blob_sha"],
                item["bytes"],
            )
            for item in arquivos
            if item["classificacao"] == "descartar-na-migracao"
        }
        self.assertEqual(
            descartados,
            {
                (
                    "SamAlencar/plataforma-projetos",
                    path,
                    None,
                    "e69de29bb2d1d6434b8b29ae775ad8c2e48c5391",
                    0,
                )
                for path in (
                    "projects/plataforma-projetos/conhecimento/.gitkeep",
                    "projects/plataforma-projetos/docs/adr/.gitkeep",
                    "projects/plataforma-projetos/docs/produto/.gitkeep",
                )
            },
        )

    def test_manifesto_tem_allowlist_exata_antes_de_qualquer_publicacao(self):
        self._assert_manifesto_fail_closed(self.arquivos)

    def test_reclassificacao_sintetica_de_documento_interno_e_bloqueada(self):
        alterado = deepcopy(self.arquivos)
        documento = next(
            item
            for item in alterado
            if item["classificacao"] == "interno-aguardando-destino-privado"
        )
        documento["classificacao"] = "publicavel-ja-migrado"
        with self.assertRaises(AssertionError):
            self._assert_manifesto_fail_closed(alterado)

    def test_substituicao_sintetica_de_documento_interno_e_bloqueada(self):
        # Contagem igual não basta: trocar identidade/destino/hash de um
        # interno (ou duplicar outro no lugar) tem de falhar.
        for mutacao in (
            lambda item: item.update(destino="outro.md"),
            lambda item: item.update(blob_sha="0" * 40, bytes=1),
            lambda item: item.update(
                origem="projects/med-hub/novo.md", destino="novo.md"
            ),
        ):
            alterado = deepcopy(self.arquivos)
            mutacao(alterado[0])
            with self.assertRaises(AssertionError):
                self._assert_manifesto_fail_closed(alterado)
        duplicado = deepcopy(self.arquivos)
        duplicado[1] = deepcopy(duplicado[0])
        with self.assertRaises(AssertionError):
            self._assert_manifesto_fail_closed(duplicado)

    def test_marcadores_vazios_classificados_para_descarte_foram_removidos(self):
        descartados = [
            item["origem"]
            for item in self.arquivos
            if item["classificacao"] == "descartar-na-migracao"
        ]
        self.assertEqual(len(descartados), 3)
        for rel in descartados:
            with self.subTest(arquivo=rel):
                self.assertFalse((RAIZ / rel).exists(), f"{rel} ainda existe")

    def test_ponteiros_citam_produto_e_manifesto(self):
        esperado = {
            "projects/med-hub/README.md": "SamAlencar/4medco-med-hub",
            "projects/plataforma-projetos/README.md": (
                "SamAlencar/plataforma-projetos"
            ),
        }
        for rel, repo in esperado.items():
            texto = (RAIZ / rel).read_text(encoding="utf-8")
            self.assertIn(repo, texto, rel)
            self.assertIn("vtx-187-manifesto.yaml", texto, rel)
            self.assertIn("VTX-187", texto, rel)

    def test_evidencia_nomeia_parcial_e_bloqueio(self):
        texto = EVIDENCIA.read_text(encoding="utf-8")
        for trecho in (
            "parcial nomeada, não concluída",
            "aguardando-destino-privado",
            "Samuel",
            "nenhum documento interno foi copiado",
        ):
            self.assertIn(trecho, texto)


    def test_diario_registra_merge_do_pr_645_sem_estado_obsoleto(self):
        diario = (RAIZ / "backlog/2026-12-17.yaml").read_text(encoding="utf-8")
        self.assertIn("PR #645 mesclado em 2026-12-17 às 04:30:18", diario)
        self.assertIn("07:30:18Z", diario)
        self.assertNotIn("PR #645 aberto", diario)
        evidencia = EVIDENCIA.read_text(encoding="utf-8")
        self.assertIn("458239d78e0f827e52c329f81b9b662fed08ac1b", evidencia)

if __name__ == "__main__":
    unittest.main()
