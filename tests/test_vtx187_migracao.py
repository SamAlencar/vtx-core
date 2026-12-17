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
