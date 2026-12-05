"""VTX-192: validar IDS offline, com o XSD do IDS 1.0 versionado no pacote."""
import hashlib
import pathlib
import socket
import tempfile
import unittest
from importlib.resources import files
from unittest import mock

try:
    from ifctester import ids

    from vtx_ifc import receitas
    TEM_IFC = True
except ImportError:
    TEM_IFC = False

PACOTE = files("vtx_ifc") if TEM_IFC else None
SHA_XSD_OFICIAL = "8975dc18bd18f08a345a430a22bf317a54d94671b7db01400042fa43b6c0d1f3"


def _sem_rede(*args, **kwargs):
    raise AssertionError(f"tentativa de rede no teste: {args!r}")


@unittest.skipUnless(TEM_IFC, "ifcopenshell/ifctester não instalados")
class TestIdsOffline(unittest.TestCase):
    def setUp(self):
        # Sem cache de execuções anteriores: o schema tem de ser montado aqui, já sem rede.
        ids.schema = None
        if hasattr(receitas, "esquema_ids"):
            receitas.esquema_ids.cache_clear()
        for alvo in ("socket.socket.connect", "socket.create_connection", "socket.getaddrinfo"):
            p = mock.patch(alvo, _sem_rede)
            p.start()
            self.addCleanup(p.stop)
        self.addCleanup(setattr, ids, "schema", None)
        self.tmp = pathlib.Path(tempfile.mkdtemp())

    def test_rede_bloqueada(self):
        with self.assertRaises(AssertionError):
            socket.create_connection(("example.com", 80))

    def test_validar_ids_offline(self):
        f = receitas.criar_modelo()
        receitas.criar_parede(f, "P1", 5.0, 0.2, 3.0, {"Pset_WallCommon": {"IsExternal": True}})
        caminho = self.tmp / "ok.ifc"
        f.write(str(caminho))
        exemplo = pathlib.Path(PACOTE.joinpath("exemplo.ids"))
        res = receitas.validar_ids(caminho, exemplo)  # o decode do ifctester já monta o schema
        self.assertIn("aprovado", res)
        self.assertTrue(res["especificacoes"])

    def test_ids_invalido_falha_offline(self):
        ruim = self.tmp / "ruim.ids"
        ruim.write_text('<ids xmlns="http://standards.buildingsmart.org/IDS"><info/></ids>', encoding="utf-8")
        with self.assertRaises(ids.IdsXmlValidationError):
            receitas.validar_ids(self.tmp / "nao-importa.ifc", ruim, validar_xsd=True)

    def test_xsd_versionado_sem_alteracao(self):
        xsd = pathlib.Path(PACOTE.joinpath("schemas", "ids-1.0.xsd"))
        self.assertEqual(hashlib.sha256(xsd.read_bytes()).hexdigest(), SHA_XSD_OFICIAL)
        self.assertTrue(pathlib.Path(PACOTE.joinpath("schemas", "NOTICE.md")).is_file())


if __name__ == "__main__":
    unittest.main()
