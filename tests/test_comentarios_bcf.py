"""VTX-157: comentários BCF ancorados e notificações com opt-out.

Exercício sintético do padrão em
``knowledge/engenharia/bim/comentarios-notificacoes.md`` sobre a
política pura ``core/comentarios_bcf.py``: âncora GlobalId/vista
fail-closed, máquina de estados, comentário idempotente, decisão de
notificação (autor, opt-out, idempotência) e serialização
``markup.bcf`` conferida por parse. Sem rede, conta ou dado pessoal.
"""

import json
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from core.comentarios_bcf import (
    comentar,
    criar_topico,
    decidir_notificacoes,
    serializar_markup_bcf,
    transicionar,
)

RAIZ = Path(__file__).resolve().parents[1]
DOC = RAIZ / "knowledge/engenharia/bim/comentarios-notificacoes.md"
GLOBAL_ID = "0u$3Kf2mP9xQwErTyUiOpA"


def topico_valido(**sobrescrita):
    dados = {
        "guid": "11111111-2222-4333-8444-555555555555",
        "projeto_id": "projeto-sintetico",
        "modelo_versao": "v3",
        "titulo": "Parede P-12 sem abertura prevista",
        "autor_id": "usuario-a",
        "atribuido_id": "usuario-b",
        "prioridade": "alta",
        "ancora_global_ids": [GLOBAL_ID],
        "vista": {
            "posicao_camera": [10.0, -6.0, 4.0],
            "direcao_camera": [-1.0, 0.6, -0.3],
            "vetor_cima": [0.0, 0.0, 1.0],
            "campo_de_visao": 55.0,
        },
        "rotulos": ["arquitetura", "pavimento-2"],
    }
    dados.update(sobrescrita)
    return criar_topico(**dados)


class TestTopicoAncorado(unittest.TestCase):
    def test_exemplo_do_documento_cria_topico_aberto(self):
        topico = topico_valido()
        self.assertEqual(topico["estado"], "aberto")
        self.assertEqual(topico["ancora_global_ids"], [GLOBAL_ID])
        self.assertEqual(topico["vista"]["campo_de_visao"], 55.0)

    def test_sem_ancora_ou_global_id_invalido_e_recusado(self):
        for ancora in ([], ["curto"], ["x" * 23], [GLOBAL_ID, "invalido!"]):
            with self.assertRaises(ValueError):
                topico_valido(ancora_global_ids=ancora)

    def test_ancora_duplicada_e_deduplicada(self):
        topico = topico_valido(ancora_global_ids=[GLOBAL_ID, GLOBAL_ID])
        self.assertEqual(topico["ancora_global_ids"], [GLOBAL_ID])

    def test_vista_invalida_e_recusada(self):
        base = topico_valido()["vista"]
        for vista in (
            None,
            {**base, "direcao_camera": [0, 0, 0]},
            {**base, "direcao_camera": [0, 0, 2]},  # paralela ao vetor cima
            {**base, "campo_de_visao": 180},
            {**base, "posicao_camera": [float("nan"), 0, 0]},
            {**base, "posicao_camera": [1, 2]},
        ):
            with self.assertRaises(ValueError):
                topico_valido(vista=vista)

    def test_titulo_prioridade_e_guid_sao_validados(self):
        for sobrescrita in (
            {"titulo": "  "},
            {"prioridade": "urgentissima"},
            {"guid": "nao-e-uuid"},
            {"modelo_versao": ""},
        ):
            with self.assertRaises(ValueError):
                topico_valido(**sobrescrita)


class TestEstadosEComentarios(unittest.TestCase):
    def test_caminho_normal_e_reabertura(self):
        topico = topico_valido()
        transicionar(topico, "em_andamento")
        transicionar(topico, "resolvido")
        transicionar(topico, "fechado")
        transicionar(topico, "aberto")
        self.assertEqual(topico["estado"], "aberto")

    def test_transicao_invalida_e_erro(self):
        topico = topico_valido()
        transicionar(topico, "fechado")
        with self.assertRaises(ValueError):
            transicionar(topico, "resolvido")
        with self.assertRaises(ValueError):
            transicionar(topico, "inexistente")

    def test_comentario_em_fechado_exige_reabertura(self):
        topico = topico_valido()
        transicionar(topico, "fechado")
        with self.assertRaises(ValueError):
            comentar(
                topico,
                guid="aaaaaaaa-bbbb-4ccc-8ddd-eeeeeeeeeeee",
                autor_id="usuario-b",
                texto="tarde demais",
                criado_em="2026-12-16T10:00:00-03:00",
            )

    def test_comentario_repetido_e_recusado(self):
        topico = topico_valido()
        dados = {
            "guid": "aaaaaaaa-bbbb-4ccc-8ddd-eeeeeeeeeeee",
            "autor_id": "usuario-b",
            "texto": "Abertura incluída na v4.",
            "criado_em": "2026-12-16T10:00:00-03:00",
        }
        comentar(topico, **dados)
        with self.assertRaises(ValueError):
            comentar(topico, **dados)
        self.assertEqual(len(topico["comentarios"]), 1)


class TestNotificacoes(unittest.TestCase):
    def test_exemplo_do_documento(self):
        entregas = decidir_notificacoes(
            evento_id="evt-1",
            evento="estado_alterado",
            autor_id="usuario-b",
            destinatarios=[
                {"usuario_id": "usuario-a", "canais": ["plataforma", "email"]},
                {
                    "usuario_id": "usuario-c",
                    "canais": ["plataforma", "email"],
                    "opt_out_email": True,
                },
            ],
        )
        self.assertEqual(
            [(e["usuario_id"], e["canal"]) for e in entregas],
            [("usuario-a", "plataforma"), ("usuario-a", "email"), ("usuario-c", "plataforma")],
        )

    def test_autor_e_opt_out_total_ou_do_topico_nao_recebem(self):
        entregas = decidir_notificacoes(
            evento_id="evt-2",
            evento="mencao",
            autor_id="usuario-a",
            destinatarios=[
                {"usuario_id": "usuario-a"},
                {"usuario_id": "usuario-b", "opt_out_total": True},
                {"usuario_id": "usuario-c", "opt_out_topico": True},
                {"usuario_id": "usuario-d"},
            ],
        )
        self.assertEqual({e["usuario_id"] for e in entregas}, {"usuario-d"})
        self.assertEqual(len(entregas), 2)  # plataforma + email

    def test_idempotencia_com_entregas_existentes_e_repetidos(self):
        existentes = [
            {"evento_id": "evt-3", "usuario_id": "usuario-a", "canal": "email"},
        ]
        entregas = decidir_notificacoes(
            evento_id="evt-3",
            evento="comentario",
            autor_id="usuario-b",
            destinatarios=[
                {"usuario_id": "usuario-a", "canais": ["plataforma", "email"]},
                {"usuario_id": "usuario-a", "canais": ["plataforma", "email"]},
            ],
            entregas_existentes=existentes,
        )
        self.assertEqual(
            [(e["usuario_id"], e["canal"]) for e in entregas],
            [("usuario-a", "plataforma")],
        )

    def test_evento_e_canal_invalidos_sao_recusados(self):
        with self.assertRaises(ValueError):
            decidir_notificacoes(evento_id="e", evento="spam", autor_id="a", destinatarios=[])
        with self.assertRaises(ValueError):
            decidir_notificacoes(
                evento_id="e",
                evento="comentario",
                autor_id="a",
                destinatarios=[{"usuario_id": "b", "canais": ["sms"]}],
            )


class TestMarkupBcf(unittest.TestCase):
    def test_serializa_subconjunto_bcf_com_escape(self):
        topico = topico_valido(titulo='Parede <P-12> & "vão"')
        comentar(
            topico,
            guid="aaaaaaaa-bbbb-4ccc-8ddd-eeeeeeeeeeee",
            autor_id="usuario-b",
            texto="Abertura incluída na v4; conferir o vão livre.",
            criado_em="2026-12-16T10:00:00-03:00",
        )
        transicionar(topico, "em_andamento")
        transicionar(topico, "resolvido")
        raiz = ET.fromstring(serializar_markup_bcf(topico))
        topico_xml = raiz.find("Topic")
        self.assertEqual(topico_xml.get("TopicStatus"), "Resolved")
        self.assertEqual(topico_xml.findtext("Title"), 'Parede <P-12> & "vão"')
        selecao = raiz.findall(".//Selection/Component")
        self.assertEqual([c.get("IfcGuid") for c in selecao], [GLOBAL_ID])
        camera = raiz.find(".//PerspectiveCamera")
        self.assertEqual(camera.findtext("FieldOfView"), "55.0")
        self.assertEqual(raiz.findtext("Comment/Author"), "usuario-b")


class TestFailClosedRevisao(unittest.TestCase):
    def test_descricao_nao_texto_e_estado_inventado_sao_recusados(self):
        with self.assertRaises(ValueError):
            topico_valido(descricao=123)
        topico = topico_valido()
        topico["estado"] = "inventado"
        with self.assertRaises(ValueError):
            comentar(
                topico,
                guid="aaaaaaaa-bbbb-4ccc-8ddd-eeeeeeeeeeee",
                autor_id="usuario-b",
                texto="oi",
                criado_em="2026-12-16T10:00:00-03:00",
            )
        with self.assertRaises(ValueError):
            serializar_markup_bcf(topico)

    def test_autor_vazio_e_entregas_invalidas_sao_recusados(self):
        with self.assertRaises(ValueError):
            decidir_notificacoes(
                evento_id="e", evento="comentario", autor_id=" ", destinatarios=[]
            )
        with self.assertRaises(ValueError):
            decidir_notificacoes(
                evento_id="e",
                evento="comentario",
                autor_id="a",
                destinatarios=[],
                entregas_existentes=None,
            )

    def test_viewpoint_tem_guid_proprio_e_deterministico(self):
        topico = topico_valido()
        raiz = ET.fromstring(serializar_markup_bcf(topico))
        viewpoint = raiz.find(".//ViewPoint")
        self.assertNotEqual(viewpoint.get("Guid"), topico["guid"])
        raiz2 = ET.fromstring(serializar_markup_bcf(topico))
        self.assertEqual(raiz2.find(".//ViewPoint").get("Guid"), viewpoint.get("Guid"))


class TestDocumentoEIndice(unittest.TestCase):
    def test_documento_cobre_aceite(self):
        texto = DOC.read_text(encoding="utf-8")
        for trecho in (
            "ancora_global_ids",
            "markup.bcf",
            "opt_out_total",
            "opt_out_email",
            "Idempotência por `(evento_id, usuario_id, canal)`",
            "Checklist de adoção",
            "nenhum e-mail é enviado",
            "VTX-144",
        ):
            self.assertIn(trecho, texto)

    def test_index_e_roteamento_apontam_para_o_documento(self):
        indice = (RAIZ / "knowledge/INDEX.md").read_text(encoding="utf-8")
        self.assertIn("engenharia/bim/comentarios-notificacoes.md", indice)
        roteamento = json.loads((RAIZ / "knowledge/roteamento.json").read_text(encoding="utf-8"))
        caminhos = [d["caminho"] for d in roteamento["documentos"]]
        self.assertIn("knowledge/engenharia/bim/comentarios-notificacoes.md", caminhos)
        intencoes = [i["esperado"] for i in roteamento["intencoes"]]
        self.assertIn("knowledge/engenharia/bim/comentarios-notificacoes.md", intencoes)


if __name__ == "__main__":
    unittest.main()
