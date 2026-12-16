import pathlib
import re
import unittest
from datetime import date, timedelta

import yaml

CAMPOS_BASE = {
    "id", "nome", "area", "tipo", "link", "licenca", "status",
    "uso_agentes", "riscos", "responsavel", "revisado_em",
}
CAMPOS_ADOTADO = {
    "licenca_spdx", "pin", "manutencao", "auditoria", "permissoes",
    "compatibilidade", "receita", "exemplo_local", "testes", "remocao",
    "custo", "proxima_revisao",
}
STATUS = {"em avaliação", "adotado", "adotado com restrições", "descartado", "depreciado"}
TIPOS = {"skill", "regras", "mcp", "componentes", "referência", "lista"}
ROOT = pathlib.Path(__file__).resolve().parents[1]
SPDX_IDS = {"MIT", "Apache-2.0", "CC-BY-SA-4.0", "CC-BY-4.0", "MPL-2.0", "LGPL-2.1-only", "LGPL-3.0-only"}
LICENSE_REF = re.compile(r"^LicenseRef-[A-Za-z0-9.-]+$")
PLACEHOLDERS = {"", "todo", "tbd", "pendente", "não informado", "nao informado"}


def _data(valor):
    try:
        return date.fromisoformat(str(valor))
    except (TypeError, ValueError):
        return None


def validar_recurso(recurso):
    erros = []
    rid = recurso.get("id", "<sem id>")
    faltando = CAMPOS_BASE - set(recurso)
    if faltando:
        erros.append(f"{rid}: campos base ausentes: {sorted(faltando)}")
        return erros

    if recurso["status"] not in STATUS:
        erros.append(f"{rid}: status inválido: {recurso['status']}")
    if recurso["tipo"] not in TIPOS:
        erros.append(f"{rid}: tipo inválido: {recurso['tipo']}")
    if not str(recurso["link"]).startswith("https://"):
        erros.append(f"{rid}: link deve ser HTTPS")
    revisado = _data(recurso["revisado_em"])
    if revisado is None:
        erros.append(f"{rid}: revisado_em inválido")

    if recurso["status"] in {"adotado", "adotado com restrições"}:
        faltando = CAMPOS_ADOTADO - set(recurso)
        if faltando:
            erros.append(f"{rid}: metadados de adoção ausentes: {sorted(faltando)}")
            return erros
        for campo in ("licenca", "licenca_spdx", "pin", "manutencao", "permissoes",
                      "compatibilidade", "receita", "exemplo_local", "testes", "remocao", "custo"):
            valor = recurso.get(campo)
            if not isinstance(valor, str) or valor.strip().lower() in PLACEHOLDERS:
                erros.append(f"{rid}: {campo} ausente ou placeholder")
        if not isinstance(recurso["licenca_spdx"], str) or not (
            recurso["licenca_spdx"] in SPDX_IDS or LICENSE_REF.fullmatch(recurso["licenca_spdx"])
        ):
            erros.append(f"{rid}: licenca_spdx inválida")
        auditoria = recurso["auditoria"]
        if not isinstance(auditoria, dict) or not {"data", "evidencia", "resultado"} <= set(auditoria):
            erros.append(f"{rid}: auditoria deve conter data, evidencia e resultado")
        else:
            data_auditoria = _data(auditoria["data"])
            if data_auditoria is None or revisado is None or data_auditoria != revisado:
                erros.append(f"{rid}: auditoria.data deve ser ISO e coincidir com revisado_em")
            if not str(auditoria["evidencia"]).strip().startswith(("https://", "knowledge/", ".cursor/", "templates/")):
                erros.append(f"{rid}: auditoria sem evidência rastreável")
            if not str(auditoria["resultado"]).strip():
                erros.append(f"{rid}: auditoria sem resultado")
        proxima = _data(recurso["proxima_revisao"])
        if proxima is None or (revisado and proxima <= revisado):
            erros.append(f"{rid}: proxima_revisao deve ser ISO posterior a revisado_em")
        elif revisado and proxima > revisado + timedelta(days=90):
            erros.append(f"{rid}: proxima_revisao excede o intervalo máximo de 90 dias")
        exemplo = pathlib.Path(recurso["exemplo_local"])
        if exemplo.is_absolute() or ".." in exemplo.parts or not (ROOT / exemplo).is_file():
            erros.append(f"{rid}: exemplo_local deve apontar para arquivo existente dentro do repositório")

    if recurso["status"] == "em avaliação":
        curadoria = recurso.get("curadoria_vtx266")
        if not isinstance(curadoria, dict):
            erros.append(f"{rid}: curadoria_vtx266 obrigatória em avaliação")
        else:
            if curadoria.get("decisao") != "manter_em_avaliacao":
                erros.append(f"{rid}: curadoria_vtx266.decisao deve ser manter_em_avaliacao")
            for campo in ("motivo", "resultado"):
                if not str(curadoria.get(campo, "")).strip():
                    erros.append(f"{rid}: curadoria_vtx266.{campo} obrigatório")
            if not str(curadoria.get("evidencia", "")).startswith(
                "https://api.github.com/repos/"
            ):
                erros.append(f"{rid}: curadoria_vtx266.evidencia deve ser endpoint oficial")
            if _data(curadoria.get("verificado_em")) is None:
                erros.append(f"{rid}: curadoria_vtx266.verificado_em deve ser ISO")

    if recurso["status"] in {"descartado", "depreciado"}:
        for campo in ("motivo_rejeicao", "substituto"):
            if not str(recurso.get(campo, "")).strip():
                erros.append(f"{rid}: {campo} obrigatório para {recurso['status']}")
    return erros


class TestRecursos(unittest.TestCase):
    def test_catalogo_valido(self):
        caminho = ROOT / "knowledge/ferramentas/recursos.yaml"
        itens = yaml.safe_load(caminho.read_text(encoding="utf-8"))["recursos"]
        ids = [r["id"] for r in itens]
        self.assertEqual(len(ids), len(set(ids)))
        for recurso in itens:
            self.assertEqual(validar_recurso(recurso), [], recurso.get("id"))

    def _adotado_valido(self):
        return {
            "id": "exemplo", "nome": "Exemplo", "area": "backend-apis",
            "tipo": "referência", "link": "https://example.test",
            "licenca": "MIT", "licenca_spdx": "MIT", "status": "adotado",
            "uso_agentes": "uso local", "riscos": "baixo",
            "responsavel": "dev-backend", "revisado_em": "2026-12-13",
            "pin": "v1.2.3", "manutencao": "revisar upstream",
            "auditoria": {"data": "2026-12-13", "evidencia": "https://example.test",
                          "resultado": "licença e escopo revisados"},
            "permissoes": "leitura", "compatibilidade": "backend-apis",
            "receita": "sem receita direta; apoia entregas comerciais",
            "exemplo_local": "knowledge/tecnologia/design-de-apis.md",
            "testes": "tests/test_recursos.py", "remocao": "remover referência",
            "custo": "sem custo de licença", "proxima_revisao": "2027-03-13",
        }

    def test_adotado_sem_campo_critico_falha(self):
        for campo in ("licenca", "licenca_spdx", "pin", "auditoria", "receita"):
            with self.subTest(campo=campo):
                recurso = self._adotado_valido()
                del recurso[campo]
                self.assertTrue(any(campo in erro for erro in validar_recurso(recurso)))

    def test_pin_auditoria_e_receita_vazios_falham(self):
        for campo in ("pin", "receita"):
            with self.subTest(campo=campo):
                recurso = self._adotado_valido()
                recurso[campo] = "pendente"
                self.assertTrue(any(campo in erro for erro in validar_recurso(recurso)))
        recurso = self._adotado_valido()
        recurso["auditoria"] = {}
        self.assertTrue(any("auditoria" in erro for erro in validar_recurso(recurso)))

    def test_spdx_e_proxima_revisao_sao_validados(self):
        recurso = self._adotado_valido()
        recurso["licenca_spdx"] = "não sei"
        recurso["proxima_revisao"] = "2026-12-01"
        erros = validar_recurso(recurso)
        self.assertTrue(any("licenca_spdx" in erro for erro in erros))
        self.assertTrue(any("proxima_revisao" in erro for erro in erros))

    def test_intervalo_de_revisao_nao_excede_90_dias(self):
        recurso = self._adotado_valido()
        recurso["proxima_revisao"] = "2027-03-14"
        self.assertTrue(any("90 dias" in erro for erro in validar_recurso(recurso)))

    def test_exemplo_local_precisa_existir_no_repositorio(self):
        recurso = self._adotado_valido()
        recurso["exemplo_local"] = "../fora.md"
        self.assertTrue(any("exemplo_local" in erro for erro in validar_recurso(recurso)))
        recurso["exemplo_local"] = "knowledge/arquivo-inexistente.md"
        self.assertTrue(any("exemplo_local" in erro for erro in validar_recurso(recurso)))

    def test_descartado_ou_depreciado_exige_motivo_e_substituto(self):
        for status in ("descartado", "depreciado"):
            with self.subTest(status=status):
                recurso = {
                    "id": "exemplo", "nome": "Exemplo", "area": "mcp", "tipo": "mcp",
                    "link": "https://example.test", "licenca": "MIT", "status": status,
                    "uso_agentes": "não usar", "riscos": "risco",
                    "responsavel": "devops-sre", "revisado_em": "2026-12-13",
                }
                erros = validar_recurso(recurso)
                self.assertTrue(any("motivo_rejeicao" in erro for erro in erros))
                self.assertTrue(any("substituto" in erro for erro in erros))

    def test_curadoria_individual_dos_31_recursos_em_avaliacao(self):
        caminho = ROOT / "knowledge/ferramentas/recursos.yaml"
        itens = yaml.safe_load(caminho.read_text(encoding="utf-8"))["recursos"]
        avaliacao = [r for r in itens if r["status"] == "em avaliação"]
        self.assertEqual(len(avaliacao), 31)
        evidencia = ROOT / "docs/evidencias/vtx-266-curadoria-31-recursos-2026-12-16.md"
        self.assertTrue(evidencia.is_file())
        texto_evidencia = evidencia.read_text(encoding="utf-8")
        for recurso in avaliacao:
            self.assertIn(f"`{recurso['id']}`", texto_evidencia)
            self.assertIn(f"| `{recurso['id']}` | manter_em_avaliacao |", texto_evidencia)
        for recurso in avaliacao:
            with self.subTest(recurso=recurso["id"]):
                curadoria = recurso.get("curadoria_vtx266")
                self.assertIsInstance(curadoria, dict)
                self.assertEqual(curadoria.get("decisao"), "manter_em_avaliacao")
                self.assertTrue(curadoria.get("motivo", "").strip())
                self.assertTrue(curadoria.get("resultado", "").strip())
                self.assertTrue(curadoria.get("evidencia", "").startswith("https://api.github.com/repos/"))
                self.assertEqual(curadoria.get("verificado_em"), "2026-12-16")
                self.assertIn("não comprova compatibilidade funcional", curadoria["resultado"])

    def test_em_avaliacao_sem_curadoria_falha(self):
        recurso = {
            "id": "exemplo", "nome": "Exemplo", "area": "mcp", "tipo": "mcp",
            "link": "https://example.test", "licenca": "MIT",
            "status": "em avaliação", "uso_agentes": "avaliar",
            "riscos": "risco", "responsavel": "devops-sre",
            "revisado_em": "2026-12-16",
        }
        self.assertTrue(any("curadoria_vtx266" in e for e in validar_recurso(recurso)))
        recurso["curadoria_vtx266"] = {"decisao": "promover", "motivo": "x",
                                       "resultado": "y", "evidencia": "https://example.test",
                                       "verificado_em": "16/12/2026"}
        erros = validar_recurso(recurso)
        self.assertTrue(any("decisao" in e for e in erros))
        self.assertTrue(any("evidencia" in e for e in erros))
        self.assertTrue(any("verificado_em" in e for e in erros))

    def test_vtx274_cada_dominio_tem_decisao_receita_e_revisao(self):
        caminho = ROOT / "knowledge/ferramentas/recursos.yaml"
        itens = {r["id"]: r for r in yaml.safe_load(caminho.read_text(encoding="utf-8"))["recursos"]}
        dominios = {
            "auth": (["supabase-auth", "jose", "authjs", "better-auth"], "receitas/auth.md"),
            "pagamentos-br": (["stripe-node", "mercadopago-sdk-nodejs"], "receitas/pagamentos-br.md"),
            "ifc-bim": (["ifcopenshell", "web-ifc", "thatopen-components"], "receitas/ifc.md"),
            "diagramas": (["diagramas-editoriais", "mermaid"], "receitas/diagramas.md"),
        }
        for dominio, (ids, receita) in dominios.items():
            with self.subTest(dominio=dominio):
                for rid in ids:
                    self.assertIn(rid, itens)
                adotados = [itens[i] for i in ids
                            if itens[i]["status"] in {"adotado", "adotado com restrições"}]
                self.assertTrue(adotados, f"{dominio} sem opção adotada")
                for recurso in adotados:
                    self.assertTrue(_data(recurso["proxima_revisao"]))
                    self.assertTrue(recurso["pin"].strip())
                    self.assertTrue(recurso["licenca_spdx"].strip())
                arquivo = ROOT / "knowledge/ferramentas" / receita
                self.assertTrue(arquivo.is_file(), receita)
                texto = arquivo.read_text(encoding="utf-8")
                self.assertIn("próxima revisão", texto)
                self.assertIn("catálogo", texto)
                for rid in ids:
                    self.assertIn(f"`{rid}`", texto)
        for rid in ("authjs", "better-auth"):
            self.assertEqual(itens[rid]["status"], "descartado")
            self.assertTrue(itens[rid]["motivo_rejeicao"].strip())
            self.assertTrue(itens[rid]["substituto"].strip())
        self.assertEqual(itens["mermaid"]["status"], "em avaliação")
        evidencia = ROOT / "docs/evidencias/vtx-274-catalogo-dominios-2026-12-16.md"
        self.assertTrue(evidencia.is_file())


if __name__ == "__main__":
    unittest.main()
