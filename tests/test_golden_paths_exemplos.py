"""Contrato dos golden paths anotados (VTX-268).

Cada padrão em knowledge/exemplos/ é autocontido (mesmas seções),
os blocos Python compilam e executam com dado sintético e os
invariantes de cada padrão estão presentes. O exercício de adaptação
executa os trechos como um agente com pouco contexto faria: só o
arquivo do padrão, sem ler a base inteira.
"""

import hashlib
import hmac
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXEMPLOS = ROOT / "knowledge/exemplos"

PADROES = {
    "01-endpoint-autorizado-rls.md": (
        "enable row level security",
        "force row level security",
        "auth.uid()",
        "with check",
    ),
    "02-formulario-acessivel.md": (
        'for="email"',
        "aria-describedby",
        'autocomplete="email"',
        'role="alert"',
    ),
    "03-webhook-idempotente-job-retry.md": (
        "compare_digest",
        "duplicado",
        "registrar_com_outbox",
        "Retry-After",
        "jitter",
    ),
    "04-migracao-e-rollback.md": (
        "expandir",
        "contrair",
        "rollback",
        "backfill",
        "substring(nome from position",
    ),
    "05-validacao-ifc.md": (
        "FILE_SCHEMA",
        "GlobalId",
        "IDS",
        "fail-closed",
    ),
}

SECOES = (
    "## Entrada",
    "## Arquivos",
    "## Código mínimo",
    "## Testes",
    "## Comandos",
    "## Erros comuns",
    "## Anti-padrões",
    "## Adaptação",
)


def blocos(texto, linguagem):
    return re.findall(rf"```{linguagem}\n(.*?)```", texto, re.S)


def carregar(arquivo):
    """Executa os blocos Python do padrão e devolve o namespace."""
    texto = (EXEMPLOS / arquivo).read_text(encoding="utf-8")
    namespace = {}
    for bloco in blocos(texto, "python"):
        exec(compile(bloco, arquivo, "exec"), namespace)  # noqa: S102
    return namespace


class TestGoldenPathsExemplos(unittest.TestCase):
    def test_cinco_padroes_com_secoes_e_invariantes(self):
        for arquivo, invariantes in PADROES.items():
            with self.subTest(arquivo=arquivo):
                caminho = EXEMPLOS / arquivo
                self.assertTrue(caminho.exists(), arquivo)
                texto = caminho.read_text(encoding="utf-8")
                posicoes = [texto.index(secao) for secao in SECOES]
                self.assertEqual(posicoes, sorted(posicoes))
                for invariante in invariantes:
                    self.assertIn(invariante, texto)
                self.assertTrue(blocos(texto, "python"), arquivo)

    def test_readme_lista_os_cinco_e_o_protocolo(self):
        texto = (EXEMPLOS / "README.md").read_text(encoding="utf-8")
        for arquivo in PADROES:
            self.assertIn(f"({arquivo})", texto)
        self.assertIn("pouco contexto", texto)
        self.assertIn("VTX-268", texto)

    def test_index_e_roteamento_registram_exemplos(self):
        index = (ROOT / "knowledge/INDEX.md").read_text(encoding="utf-8")
        roteamento = json.loads(
            (ROOT / "knowledge/roteamento.json").read_text(encoding="utf-8")
        )
        fora = {item["caminho"] for item in roteamento["fora_roteamento"]}
        for arquivo in ["README.md", *PADROES]:
            with self.subTest(arquivo=arquivo):
                self.assertIn(f"exemplos/{arquivo}", index)
                self.assertIn(f"knowledge/exemplos/{arquivo}", fora)

    def test_adaptacao_endpoint_recusa_sem_sessao_e_filtra_dono(self):
        ns = carregar("01-endpoint-autorizado-rls.md")

        class Banco:
            def consultar(self, sql, parametros):
                self.parametros = parametros
                return [{"id": "1", "titulo": "exemplo"}]

        class Sessao:
            dono_id = "dono-a"

        banco = Banco()
        status, _ = ns["listar_recursos"](object(), banco)
        self.assertEqual(status, 401)

        class SessaoVazia:
            dono_id = "   "

        status, _ = ns["listar_recursos"](SessaoVazia(), banco)
        self.assertEqual(status, 401)
        status, corpo = ns["listar_recursos"](Sessao(), banco)
        self.assertEqual(status, 200)
        self.assertEqual(banco.parametros, ("dono-a",))
        self.assertEqual(corpo["recursos"][0]["titulo"], "exemplo")

    def test_adaptacao_formulario_valida_por_campo(self):
        ns = carregar("02-formulario-acessivel.md")
        self.assertEqual(
            ns["validar"]({"email": "a@exemplo.com", "mensagem": "olá"}), {}
        )
        erros = ns["validar"]({"email": "sem-arroba", "mensagem": " "})
        self.assertEqual(sorted(erros), ["email", "mensagem"])
        erros = ns["validar"]({"email": "a@b@c.com", "mensagem": 42})
        self.assertEqual(sorted(erros), ["email", "mensagem"])
        self.assertEqual(sorted(ns["validar"](None)), ["email", "mensagem"])

    def test_adaptacao_webhook_assinatura_e_retry_com_teto(self):
        ns = carregar("03-webhook-idempotente-job-retry.md")
        segredo = b"segredo-sintetico-de-teste"
        corpo = b'{"id": "evt-1"}'
        assinatura = hmac.new(segredo, corpo, hashlib.sha256).hexdigest()
        self.assertTrue(ns["assinatura_valida"](corpo, assinatura, segredo))
        self.assertFalse(ns["assinatura_valida"](corpo, "0" * 64, segredo))
        self.assertFalse(ns["assinatura_valida"](corpo, None, segredo))
        self.assertFalse(ns["assinatura_valida"](corpo, 123, segredo))
        self.assertFalse(ns["assinatura_valida"](corpo, assinatura, b""))

        class Eventos:
            def __init__(self):
                self.registrados = set()

            def interpretar(self, corpo_cru):
                return json.loads(corpo_cru)

            def registrar_com_outbox(self, evento_id):
                if evento_id in self.registrados:
                    return False
                self.registrados.add(evento_id)
                return True

        eventos = Eventos()
        status, _ = ns["receber"](corpo, assinatura, segredo, eventos)
        self.assertEqual(status, 202)
        status, corpo_resp = ns["receber"](corpo, assinatura, segredo, eventos)
        self.assertEqual((status, corpo_resp), (200, {"duplicado": True}))
        sem_id = b'{"tipo": "x"}'
        assinatura_sem_id = hmac.new(segredo, sem_id, hashlib.sha256).hexdigest()
        status, _ = ns["receber"](sem_id, assinatura_sem_id, segredo, eventos)
        self.assertEqual(status, 400)
        esperas = [ns["espera_retry"](n, lambda: 0.5) for n in range(8)]
        self.assertTrue(all(0 < espera <= 60 for espera in esperas))
        self.assertLess(esperas[0], esperas[-1])

    def test_adaptacao_migracao_leitura_tolerante(self):
        ns = carregar("04-migracao-e-rollback.md")
        self.assertEqual(
            ns["nome_completo"]({"nome": "Ana", "sobrenome": "Exemplo"}),
            "Ana Exemplo",
        )
        self.assertEqual(ns["nome_completo"]({"nome": "Ana Exemplo"}),
                         "Ana Exemplo")
        self.assertEqual(
            ns["nome_completo"](
                {"nome": "Ana", "sobrenome": "Maria Exemplo"}
            ),
            "Ana Maria Exemplo",
        )
        with self.assertRaises(ValueError):
            ns["nome_completo"]({"nome": "  "})
        with self.assertRaises(ValueError):
            ns["nome_completo"](None)

    def test_adaptacao_ifc_cabecalho_e_global_ids(self):
        ns = carregar("05-validacao-ifc.md")
        valido = "ISO-10303-21;\nFILE_SCHEMA(('IFC4'));"
        self.assertEqual(ns["validar_cabecalho"](valido), [])
        self.assertTrue(ns["validar_cabecalho"]("sem cabecalho"))
        self.assertTrue(
            ns["validar_cabecalho"]("ISO-10303-21;\nFILE_SCHEMA(('IFC2X3'));")
        )
        bom = "0" * 22
        self.assertEqual(ns["validar_global_ids"]([bom]), [])
        self.assertTrue(ns["validar_global_ids"](["curto"]))
        self.assertTrue(ns["validar_global_ids"]([bom, bom]))
        self.assertTrue(ns["validar_cabecalho"](None))
        self.assertTrue(ns["validar_global_ids"](None))
        self.assertTrue(ns["validar_global_ids"]([bom, None, bom]))


if __name__ == "__main__":
    unittest.main()
