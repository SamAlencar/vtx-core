"""VTX-162: contrato da preparação do dataset de fine-tuning.

A captura não está ativada: o teste trava estado, esquema, consentimento,
anonimização, opt-out, retenção, curadoria/vieses, o exemplo sintético do
documento e o validador fail-closed (sem consentimento, com identificador
pessoal e fora do esquema são recusados sem ecoar o valor).
"""

import copy
import importlib.util
import json
import re
import tempfile
import unittest
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parents[1]
DOC = RAIZ / "knowledge/engenharia/ia/dataset-fine-tuning.md"
EVIDENCIA = RAIZ / "docs/evidencias/vtx-162-dataset-fine-tuning-2026-12-17.md"

_spec = importlib.util.spec_from_file_location(
    "validar_dataset_fine_tuning",
    RAIZ / "scripts/validar_dataset_fine_tuning.py",
)
validador = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(validador)


def exemplo_sintetico():
    texto = DOC.read_text(encoding="utf-8")
    bloco = re.search(r"```json\n(.*?)```", texto, re.DOTALL)
    assert bloco is not None
    return json.loads(bloco.group(1))


def registro_consentido():
    registro = exemplo_sintetico()
    registro["id_registro"] = "reg-00000001"
    registro["origem"] = "consentido"
    registro["pedido"]["canal"] = "chat"
    registro["consentimento"] = {
        "estado": "concedido",
        "versao_termo": "termo-teste-v1",
        "registrado_em": "2026-12-17",
        "escopo": ["fine_tuning"],
        "opt_out_disponivel": True,
    }
    return registro


class TestVTX162DatasetFineTuning(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.texto = DOC.read_text(encoding="utf-8")
        cls.minusculo = cls.texto.lower()

    def test_estado_preparacao_nao_ativada(self):
        self.assertIn("preparação completa, captura NÃO ativada", self.texto)
        self.assertIn("Nenhum dado real foi capturado", self.texto)
        self.assertIn("fine-tuning foi feito", self.minusculo)
        self.assertIn("adiada até 3 clientes pagantes", self.minusculo)

    def test_aceite_esquema_e_consentimento(self):
        for trecho in (
            "## 2. Esquema do registro (versão 1)",
            "## 3. Consentimento explícito",
            "Opt-in separado e específico",
            "Sem consentimento presumido",
            "pedido → ação",
            "contexto_ifc",
            "resultado.estado",
            "metadados.retencao_ate",
        ):
            self.assertIn(trecho, self.texto)

    def test_anonimizacao_opt_out_e_retencao(self):
        for trecho in (
            "## 4. Anonimização",
            "## 5. Opção de sair (opt-out) e revogação",
            "## 6. Retenção e exclusão",
            "GlobalId real nunca entra",
            "Teto de 24 meses",
            "não \"desaprende\"",
        ):
            self.assertIn(trecho, self.texto)

    def test_qualidade_curadoria_e_vieses(self):
        for trecho in (
            "## 7. Qualidade, curadoria e vieses",
            "Deduplicação",
            "sem vazamento",
            "Vieses conhecidos e mitigação",
            "Norma não nasce do dataset",
            "VTX-163",
        ):
            self.assertIn(trecho, self.texto)

    def test_fronteiras_e_checklist_com_donos(self):
        for trecho in (
            "VTX-150",
            "VTX-146",
            "VTX-160",
            "VTX-161",
            "VTX-083",
            "## 10. Checklist de ativação (portões e donos)",
            "decisão de ativar a",
        ):
            self.assertIn(trecho, self.texto)

    def test_links_relativos_existem(self):
        for alvo in (
            "../../conformidade/ia-privacidade.md",
            "funcoes-de-dominio.md",
            "evals.md",
            "../../processos/programa-alpha.md",
            "../../../scripts/validar_dataset_fine_tuning.py",
        ):
            self.assertIn(f"]({alvo})", self.texto)
            self.assertTrue((DOC.parent / alvo).resolve().is_file(), alvo)

    def test_exemplo_sintetico_do_documento_valida(self):
        registro = exemplo_sintetico()
        self.assertEqual(registro["origem"], "sintetico")
        self.assertEqual(validador.validar_registro(registro), [])
        self.assertEqual(validador.validar_registro(registro_consentido()), [])

    def test_sem_consentimento_recusa(self):
        for estado in ("ausente", "revogado", "sintetico_sem_titular"):
            registro = registro_consentido()
            registro["consentimento"]["estado"] = estado
            erros = validador.validar_registro(registro)
            self.assertTrue(
                any("sem_consentimento_vigente" in erro for erro in erros),
                (estado, erros),
            )
        registro = registro_consentido()
        registro["consentimento"]["versao_termo"] = None
        self.assertTrue(validador.validar_registro(registro))
        registro = registro_consentido()
        registro["consentimento"]["opt_out_disponivel"] = False
        erros = validador.validar_registro(registro)
        self.assertTrue(any("opt_out_obrigatorio" in erro for erro in erros))
        registro = registro_consentido()
        registro["consentimento"]["escopo"] = ["avaliacao"]
        erros = validador.validar_registro(registro)
        self.assertTrue(any("sem_fine_tuning" in erro for erro in erros))

    def test_identificador_pessoal_recusa_sem_ecoar(self):
        casos = []
        registro = registro_consentido()
        registro["pedido"]["texto"] = "Enviar para pessoa@exemplo.test a parede."
        casos.append(registro)
        registro = registro_consentido()
        registro["pedido"]["texto"] = "Parede do CPF 123.456.789-00 no fundo."
        casos.append(registro)
        registro = registro_consentido()
        registro["acao"]["parametros"]["nome_cliente"] = "alguem"
        casos.append(registro)
        registro = registro_consentido()
        registro["contexto_ifc"]["elementos"][0]["propriedades"]["global_id"] = "x"
        casos.append(registro)
        for registro in casos:
            erros = validador.validar_registro(registro)
            self.assertTrue(erros)
            junto = " ".join(erros)
            self.assertNotIn("pessoa@exemplo.test", junto)
            self.assertNotIn("123.456.789-00", junto)
            self.assertNotIn("alguem", junto)

    def test_fora_do_esquema_recusa(self):
        registro = registro_consentido()
        registro["campo_extra"] = True
        erros = validador.validar_registro(registro)
        self.assertTrue(any("campo_fora_do_esquema" in erro for erro in erros))
        registro = registro_consentido()
        del registro["consentimento"]
        erros = validador.validar_registro(registro)
        self.assertTrue(any("campo_ausente" in erro for erro in erros))
        registro = registro_consentido()
        registro["versao_esquema"] = 2
        self.assertTrue(validador.validar_registro(registro))
        registro = registro_consentido()
        registro["anonimizacao"]["aplicada"] = False
        erros = validador.validar_registro(registro)
        self.assertTrue(any("anonimizacao_obrigatoria" in erro for erro in erros))
        registro = registro_consentido()
        registro["metadados"]["retencao_ate"] = "2030-01-01"
        erros = validador.validar_registro(registro)
        self.assertTrue(any("fora_do_teto_de_retencao" in erro for erro in erros))
        registro = registro_consentido()
        registro["resultado"]["estado"] = "rejeitado"
        erros = validador.validar_registro(registro)
        self.assertTrue(any("descartar" in erro for erro in erros))

    def test_catalogo_roteamento_e_index(self):
        catalogo = yaml.safe_load(
            (RAIZ / "knowledge/catalogo.yaml").read_text(encoding="utf-8")
        )
        documentos = catalogo["documentos"]
        registros = {item["caminho"]: item for item in documentos}
        item = registros["knowledge/engenharia/ia/dataset-fine-tuning.md"]
        self.assertEqual(item["maturidade"], "experimental")
        self.assertEqual(item["proprietario"], "agente-orquestrador")
        self.assertEqual(item["uso"]["classe"], "desenvolvimento")
        self.assertEqual(item["uso"]["carga"], "sob_demanda")
        self.assertIn("VTX-162", item["evidencia"])
        pendentes = [x for x in documentos if x.get("curadoria") == "pendente"]
        contagem = (
            len(documentos),
            len(documentos) - len(pendentes),
            len(pendentes),
        )
        self.assertEqual(contagem, (145, 135, 10))
        for referencia in item["referencias"]:
            self.assertTrue((RAIZ / referencia).is_file(), referencia)
        roteamento = json.loads(
            (RAIZ / "knowledge/roteamento.json").read_text(encoding="utf-8")
        )
        fora = {x["caminho"] for x in roteamento["fora_roteamento"]}
        self.assertIn("knowledge/engenharia/ia/dataset-fine-tuning.md", fora)
        indice = (RAIZ / "knowledge/INDEX.md").read_text(encoding="utf-8")
        self.assertIn("(engenharia/ia/dataset-fine-tuning.md)", indice)
        self.assertIn("VTX-162, aguardando", indice)
        self.assertIn("| 125 | [Dataset de fine-tuning", indice)
        numeros = [
            int(linha.split("|")[1])
            for linha in indice.splitlines()
            if linha.startswith("| ") and linha.split("|")[1].strip().isdigit()
        ]
        self.assertEqual(len(numeros), len(set(numeros)))

    def test_backlog_parcial_nomeada_uma_entrada(self):
        mestre = yaml.safe_load(
            (RAIZ / "backlog/projeto.yaml").read_text(encoding="utf-8")
        )
        tarefas = {t["id"]: t for t in mestre["tarefas"]}
        self.assertEqual(tarefas["VTX-162"]["status"], "aguardando")
        self.assertEqual(
            tarefas["VTX-162"]["entregavel"],
            "knowledge/engenharia/ia/dataset-fine-tuning.md",
        )
        self.assertIn("parcial nomeada", tarefas["VTX-162"]["notas"])
        diario = yaml.safe_load(
            (RAIZ / "backlog/2026-12-17.yaml").read_text(encoding="utf-8")
        )
        entradas = [t for t in diario["tarefas"] if t["id"] == "VTX-162"]
        self.assertEqual(len(entradas), 1)
        self.assertEqual(entradas[0]["status"], "aguardando")
        self.assertIn("Parcial nomeada (não concluída)", entradas[0]["notas"])

    def test_evidencia_com_reuso_e_restante(self):
        texto = EVIDENCIA.read_text(encoding="utf-8")
        for trecho in (
            "Declaração de reuso",
            "parcial nomeada",
            "143 registros, 132 completos, 11 pendentes, 0 sem registro",
            "Produtor não mescla",
        ):
            self.assertIn(trecho, texto)

    def test_endurecimento_fail_closed_tipos_e_cronologia(self):
        # Tipos nao-hashable recusam com codigo, sem excecao/traceback.
        for mutar in (
            lambda r: r["consentimento"].update(escopo=[["fine_tuning"]]),
            lambda r: r.update(origem=["consentido"]),
            lambda r: r["pedido"].update(canal=["chat"]),
            lambda r: r.update(versao_esquema=1.0),
            lambda r: r["metadados"].update(criado_em="2026-12-17"),
            lambda r: r["consentimento"].update(registrado_em="2027-06-01"),
            lambda r: r["anonimizacao"].update(verificado_em="2027-06-01"),
            lambda r: r["acao"]["parametros"].update(x=float("nan")),
            lambda r: r["acao"]["parametros"].update(x=float("inf")),
            lambda r: r["contexto_ifc"]["elementos"][0].update(ref_anonima=["x"]),
            lambda r: r["resultado"].update(estado=["aceito"]),
        ):
            registro = registro_consentido()
            mutar(registro)
            self.assertTrue(validador.validar_registro(registro))

    def test_endurecimento_identificador_sem_ecoar(self):
        casos = []
        registro = registro_consentido()
        registro["acao"]["parametros"]["nome_do_cliente"] = "alguem"
        casos.append(registro)
        registro = registro_consentido()
        registro["pedido"]["texto"] = "Parede do CPF 12345678900 no fundo."
        casos.append(registro)
        registro = registro_consentido()
        registro["pedido"]["texto"] = "Ver www.exemplo.test e a parede."
        casos.append(registro)
        registro = registro_consentido()
        registro["consentimento"]["versao_termo"] = "pessoa@exemplo.test"
        casos.append(registro)
        registro = registro_consentido()
        registro["pessoa@exemplo.test"] = True
        casos.append(registro)
        # Chave concatenada de identificador e CPF espacado (revisor).
        for chave in ("globalid", "nomecliente", "username", "emailcliente"):
            registro = registro_consentido()
            registro["acao"]["parametros"][chave] = "alguem"
            casos.append(registro)
        registro = registro_consentido()
        registro["pedido"]["texto"] = "Parede do CPF 123 456 789 00 no fundo."
        casos.append(registro)
        for registro in casos:
            erros = validador.validar_registro(registro)
            self.assertTrue(erros)
            junto = " ".join(erros)
            self.assertNotIn("pessoa@exemplo.test", junto)
            self.assertNotIn("12345678900", junto)
            self.assertNotIn("alguem", junto)

    def test_cli_json_estrito_e_id_duplicado_no_lote(self):
        for conteudo in (
            '{"a": 1, "a": 2}',
            '{"a": NaN}',
            '{"a": Infinity}',
            "[" * 20000 + "]" * 20000,
        ):
            with tempfile.NamedTemporaryFile(
                "w", suffix=".json", encoding="utf-8"
            ) as arquivo:
                arquivo.write(conteudo)
                arquivo.flush()
                self.assertEqual(validador.main(["x", arquivo.name]), 2)
        lote = [registro_consentido(), registro_consentido()]
        with tempfile.NamedTemporaryFile(
            "w", suffix=".json", encoding="utf-8"
        ) as arquivo:
            json.dump(lote, arquivo)
            arquivo.flush()
            self.assertEqual(validador.main(["x", arquivo.name]), 1)

    def test_evidencia_endurecimento_com_reuso(self):
        texto = (
            RAIZ
            / "docs/evidencias/vtx-162-endurecimento-validador-2026-12-17.md"
        ).read_text(encoding="utf-8")
        for trecho in (
            "Declaração de reuso",
            "parcial nomeada",
            "duplicado_no_lote",
            "Produtor não mescla",
        ):
            self.assertIn(trecho, texto)

    def test_endurecimento2_identificador_numerico_e_segredo(self):
        # Documento/telefone como numero e chave de segredo em ingles
        # ou portugues recusam sem ecoar o valor.
        casos = []
        for chave, valor in (
            ("documento", 12345678901),
            ("documento", 12345678000199),
            ("api_key", "valor-sintetico"),
            ("password", "valor-sintetico"),
            ("secret", "valor-sintetico"),
            ("credencial", "valor-sintetico"),
            ("whatsapp", "valor-sintetico"),
        ):
            registro = registro_consentido()
            registro["acao"]["parametros"][chave] = valor
            casos.append(registro)
        registro = registro_consentido()
        registro["contexto_ifc"]["elementos"][0]["propriedades"]["latitude"] = -22.1
        casos.append(registro)
        # Segredo colado como valor: montado em runtime, nunca literal.
        for valor in (
            "eyJ" + "hbGciOiJIUzI1NiJ9" + "." + "eyJzdWIiOiIxMjM0NTY3ODkwIn0"
            + "." + "assinatura",
            "Bearer " + "abc12345xyz",
            "sk-" + "a1" * 12,
        ):
            registro = registro_consentido()
            registro["acao"]["parametros"]["cabecalho"] = valor
            casos.append(registro)
        for registro in casos:
            erros = validador.validar_registro(registro)
            self.assertTrue(erros)
            self.assertNotIn("12345678901", " ".join(erros))
            self.assertNotIn("valor-sintetico", " ".join(erros))

    def test_endurecimento2_ofuscacao_e_rotulos(self):
        for texto in (
            "Criar parede no CEP 19000-000.",
            "Enviar para pessoa @ exemplo.test.",
            "Enviar para pessoa(arroba)exemplo.test.",
            "Enviar para pessoa\u200b@exemplo.test.",
            "Empresa 12 345 678 0001 99 pediu parede.",
            "Documento 123.456.789 00 pediu parede.",
        ):
            registro = registro_consentido()
            registro["pedido"]["texto"] = texto
            self.assertTrue(validador.validar_registro(registro), texto)
        # Rotulo de versao/modelo, nome de funcao e id nao sao texto
        # livre identificavel; endpoint nao e nome de modelo.
        for mutar in (
            lambda r: r["consentimento"].update(versao_termo="termo do cliente"),
            lambda r: r["metadados"].update(versao_prompt="prompt do cliente"),
            lambda r: r["metadados"].update(modelo="api.exemplo.test/v1"),
            lambda r: r["metadados"].update(modelo="modelo do cliente"),
            lambda r: r["acao"].update(funcao="criar_para_cliente_exemplo"),
            lambda r: r.update(id_registro="registro-cliente-exemplo"),
        ):
            registro = registro_consentido()
            mutar(registro)
            self.assertTrue(validador.validar_registro(registro))
        registro = registro_consentido()
        registro["metadados"]["modelo"] = "modelo-x/v2.1"
        self.assertEqual(validador.validar_registro(registro), [])

    def test_endurecimento2_datas_canonicas_e_futuro(self):
        for mutar in (
            lambda r: r["anonimizacao"].update(verificado_em="20261217"),
            lambda r: r["anonimizacao"].update(verificado_em="2026-W51-4"),
            lambda r: r["consentimento"].update(registrado_em="20261217"),
            lambda r: r["metadados"].update(
                criado_em="2099-01-01T00:00:00-03:00",
                retencao_ate="2100-12-31",
            ),
            lambda r: r["acao"]["parametros"].update(comprimento_mm=10**30),
        ):
            registro = registro_consentido()
            mutar(registro)
            self.assertTrue(validador.validar_registro(registro))

    def test_evidencia_endurecimento2_com_reuso(self):
        texto = (
            RAIZ
            / "docs/evidencias/vtx-162-endurecimento2-validador-2026-12-17.md"
        ).read_text(encoding="utf-8")
        for trecho in (
            "Declaração de reuso",
            "parcial nomeada",
            "documento_numerico",
            "Produtor não mescla",
        ):
            self.assertIn(trecho, texto)


    def test_revisao_rotulo_concatenado_e_ofuscacao(self):
        # Correcao do revisor: rotulo/id com token identificador mesmo
        # concatenado, chave de segredo concatenada e ofuscacao por
        # palavra/separador nao passam.
        for mutar in (
            lambda r: r["consentimento"].update(versao_termo="termo-cliente-v1"),
            lambda r: r["metadados"].update(versao_prompt="prompt-cliente-v1"),
            lambda r: r["metadados"].update(modelo="modelo-cliente-exemplo"),
            lambda r: r["metadados"].update(modelo="cliente-exemplo.com"),
            lambda r: r.update(id_registro="registrocliente123"),
            lambda r: r["acao"]["parametros"].update(minhasenha="x"),
            lambda r: r["acao"]["parametros"].update(tokenapi="x"),
            lambda r: r["acao"]["parametros"].update(valor=12345678901.5),
            lambda r: r["acao"]["parametros"].update(valor=10**12),
        ):
            registro = registro_consentido()
            mutar(registro)
            self.assertTrue(validador.validar_registro(registro))
        for texto in (
            "Enviar para pessoa arroba exemplo ponto com.",
            "Documento 123_456_789_00 pediu parede.",
            "Empresa 12_345_678_0001_90 pediu parede.",
            "Ligar 11 3456-7890 sobre a parede.",
            "Criar parede no CEP 01310 100.",
            "Ver exemplo.com/caminho da parede.",
            "Cabecalho Bearer: " + "abc12345xyz",
            "Chave " + "ghp_" + "A" * 36,
        ):
            registro = registro_consentido()
            registro["pedido"]["texto"] = texto
            self.assertTrue(validador.validar_registro(registro), texto)
        # Rotulo legitimo com versao numerica nao e dominio nem nome.
        registro = registro_consentido()
        registro["metadados"]["modelo"] = "modelo-x/v2.1"
        self.assertEqual(validador.validar_registro(registro), [])

    def test_revisao_758_ofuscacao_dominio_e_segredo(self):
        # Correcao do revisor do PR #758: invisivel de formato, e-mail
        # [at]/[dot], separador repetido/virgula/barra, telefone com
        # ponto, dominio nu, IP, coordenada, cartao, segredo com
        # prefixo novo e chave identificadora nova recusam sem ecoar.
        for texto in (
            "Enviar para pessoa\u2060@exemplo.test a parede.",
            "Enviar para pessoa\u00ad@exemplo.test a parede.",
            "Enviar para pessoa[at]exemplo.test a parede.",
            "Enviar para pessoa(at)exemplo.test a parede.",
            "Enviar para pessoa@exemplo[.]test a parede.",
            "Enviar para pessoa@exemplo(dot)test a parede.",
            "Documento 123..456..789--00 pediu parede.",
            "Documento 123  456  789  00 pediu parede.",
            "Documento 123,456,789-00 pediu parede.",
            "Documento 123|456|789|00 pediu parede.",
            "Documento 123\u2013456\u2013789\u201300 pediu parede.",
            "Empresa 12,345,678/0001-90 pediu parede.",
            "Ligar 11.98765.4321 sobre a parede.",
            "Ligar 11 9 8765 4321 sobre a parede.",
            "Criar parede no CEP 01310--100.",
            "Ver exemplo.com da parede.",
            "Ver sub.exemplo.com.br da parede.",
            "Servidor 192.168.10.25 da parede.",
            "Local -22.123456, -47.123456 da parede.",
            "Cartao 4111 1111 1111 1111 da parede.",
            "Cabecalho Bearer:abc12345xyz da parede.",
            "Chave " + "sk_live_" + "A" * 24 + " da parede.",
            "Chave " + "gho_" + "A" * 36 + " da parede.",
            "Chave " + "glpat-" + "A" * 20 + " da parede.",
            "Chave " + "whsec_" + "A" * 24 + " da parede.",
            "-----BEGIN " + "PRIVATE KEY----- da parede.",
            "Senha: valor-sintetico-123 da parede.",
        ):
            registro = registro_consentido()
            registro["pedido"]["texto"] = texto
            erros = validador.validar_registro(registro)
            self.assertTrue(erros, texto)
            self.assertNotIn("valor-sintetico-123", " ".join(erros))
        for chave in (
            "passaporte", "cnh", "data_nascimento", "contato", "pix",
            "cartao", "cvv", "iban", "agencia", "obra", "projeto",
            "cidade", "bairro", "rua", "tel", "cel", "documento",
            "empreendimento", "condominio",
        ):
            registro = registro_consentido()
            registro["acao"]["parametros"][chave] = "sintetico"
            self.assertTrue(validador.validar_registro(registro), chave)
        # Legitimo nao sobrebloqueia: dimensao, versao, arquivo IFC,
        # tipo de projeto/obra e pixel/piso continuam validos.
        for texto in (
            "Parede de 3000 mm por 2100 mm, versao 1.2.3, arquivo parede.ifc.",
            "Medida 12345.678 mm de comprimento e 0,15 m de espessura.",
        ):
            registro = registro_consentido()
            registro["pedido"]["texto"] = texto
            self.assertEqual(validador.validar_registro(registro), [], texto)
        for chave, valor in (
            ("tipo_projeto", "residencial"),
            ("tipo_obra", "reforma"),
            ("pixel_mm", 10),
            ("piso", "tipo"),
        ):
            registro = registro_consentido()
            registro["acao"]["parametros"][chave] = valor
            self.assertEqual(validador.validar_registro(registro), [], chave)

    def test_revisao_769_separador_repetido_sem_teto(self):
        # Correcao do revisor do PR #769: o teto de 1-3 separadores
        # entre grupos de CPF/CNPJ deixava 4+ escaparem; o mesmo teto
        # existia em CEP (1-2) e separador unico em cartao, telefone,
        # IP, dominio, e-mail e coordenada. So sintentico, sem ecoar.
        for texto in (
            "Documento 000....000....000....00 pediu parede.",
            "Documento 000....000.000-00 pediu parede.",
            "Empresa 00....000....000....0000....00 pediu parede.",
            "Empresa 00.000.000/0000----00 pediu parede.",
            "Documento 000____000____000____00 pediu parede.",
            "Criar parede no CEP 01310---100.",
            "Criar parede no CEP 01310    100.",
            "Cartao 4111----1111----1111----1111 da parede.",
            "Ligar (11) 98765----4321 sobre a parede.",
            "Ligar 11----98765----4321 sobre a parede.",
            "Ligar 11..3456..7890 sobre a parede.",
            "Servidor 192..168..10..25 da parede.",
            "Enviar para pessoa@exemplo....test a parede.",
            "Ver exemplo....com da parede.",
            "Local -22....123456, -47....123456 da parede.",
        ):
            registro = registro_consentido()
            registro["pedido"]["texto"] = texto
            self.assertTrue(validador.validar_registro(registro), texto)
        # Legitimo nao sobrebloqueia: dimensao, versao, arquivo e
        # faixa continuam validos, inclusive com ponto repetido fora
        # de agrupamento identificador e medida 12345.678 mm (o CEP
        # nao aceita ponto justamente por ela).
        for texto in (
            "Parede de 3000 mm por 2100 mm, versao 1.2.3, "
            "arquivo parede.ifc.",
            "Medida 12345.678 mm de comprimento e 0,15 m de espessura.",
            "Versao 1....2....3 do arquivo parede....ifc.",
            "Faixa 1000----2000 mm, versao 2.0.1, data 2026-12-18.",
        ):
            registro = registro_consentido()
            registro["pedido"]["texto"] = texto
            self.assertEqual(validador.validar_registro(registro), [], texto)
        for chave, valor in (
            ("tipo_projeto", "residencial"),
            ("tipo_obra", "reforma"),
            ("pixel_mm", 10),
            ("piso", "tipo"),
        ):
            registro = registro_consentido()
            registro["acao"]["parametros"][chave] = valor
            self.assertEqual(validador.validar_registro(registro), [], chave)

    def test_revisao_769_continuidade_separadores(self):
        # Continuidade da revisao do PR #769 (CI vermelho era registro
        # de frequencia com uso fora do enum, nao o validador): o mesmo
        # mecanismo de separador entre grupos escapava com pontuacao
        # fora da classe estreita, colchetes, ditado ponto/traco e
        # separador alternativo em CEP/cartao/telefone/IP/coordenada.
        # So sintetico, sem ecoar valor.
        for texto in (
            "Documento 123;456;789;00 pediu parede.",
            "Documento 123*456*789*00 pediu parede.",
            "Documento 123\\456\\789\\00 pediu parede.",
            "Documento 123#456#789#00 pediu parede.",
            "Documento 123\u00b7456\u00b7789\u00b700 pediu parede.",
            "Documento 123\u2022456\u2022789\u202200 pediu parede.",
            "Documento 123(456)(789)(00) pediu parede.",
            "Documento 123[456][789][00] pediu parede.",
            "Documento 123 ponto 456 ponto 789 traco 00 pediu parede.",
            "Empresa 12;345;678;0001;90 pediu parede.",
            "Empresa 12\\345\\678\\0001\\90 pediu parede.",
            "Criar parede no CEP 01310_100.",
            "Criar parede no CEP 01310/100.",
            "Criar parede no CEP 01310;100.",
            "Cartao 4111_1111_1111_1111 da parede.",
            "Cartao 4111/1111/1111/1111 da parede.",
            "Cartao 4111;1111;1111;1111 da parede.",
            "Ligar 11_98765_4321 sobre a parede.",
            "Ligar 11/98765/4321 sobre a parede.",
            "Servidor 192,168,10,25 da parede.",
            "Servidor 192_168_10_25 da parede.",
            "Local -22.123456; -47.123456 da parede.",
            "Local -22,123456; -47,123456 da parede.",
            "Local -22.123456 -47.123456 da parede.",
        ):
            registro = registro_consentido()
            registro["pedido"]["texto"] = texto
            self.assertTrue(validador.validar_registro(registro), texto)
        # Legitimo nao sobrebloqueia: grupo solto, lista com virgula
        # espacada, medida com virgula decimal e dimensao continuam.
        for texto in (
            "Codigo 123;456 da parede de 3000 mm.",
            "Matriz 4111, 1111 da parede, versao 1.2.3.",
            "Medida 01310,100 mm e 12345.678 mm de parede.",
            "Parede de 22,5 por 47,5, arquivo parede.ifc.",
        ):
            registro = registro_consentido()
            registro["pedido"]["texto"] = texto
            self.assertEqual(validador.validar_registro(registro), [], texto)

    def test_revisao_769_simbolo_fora_da_classe(self):
        # Rodada das 04:35: simbolo fora da classe estreita de
        # pontuacao (secao, estrela, euro, paragrafo), ditado
        # barra/virgula e separador alternativo *|#@ em CEP, cartao,
        # telefone, IP, coordenada, e-mail e dominio escapavam do
        # mesmo mecanismo de separador entre grupos. So sintetico.
        for texto in (
            "Documento 123\u00a7456\u00a7789\u00a700 pediu parede.",
            "Documento 123\u2605456\u2605789\u260500 pediu parede.",
            "Documento 123\u20ac456\u20ac789\u20ac00 pediu parede.",
            "Documento 123 barra 456 barra 789 barra 00 pediu parede.",
            "Documento 123 virgula 456 virgula 789 virgula 00 parede.",
            "Empresa 12\u00b6345\u00b6678\u00b60001\u00b690 parede.",
            "Criar parede no CEP 01310*100.",
            "Criar parede no CEP 01310|100.",
            "Criar parede no CEP 01310\u00a7100.",
            "Cartao 4111*1111*1111*1111 da parede.",
            "Cartao 4111|1111|1111|1111 da parede.",
            "Ligar (11) 98765*4321 sobre a parede.",
            "Ligar 11*98765*4321 sobre a parede.",
            "Servidor 192*168*10*25 da parede.",
            "Servidor 192|168|10|25 da parede.",
            "Local -22*123456 -47*123456 da parede.",
            "Local -22.123456|-47.123456 da parede.",
            "Enviar para pessoa@exemplo*test a parede.",
            "Ver exemplo*com da parede.",
        ):
            registro = registro_consentido()
            registro["pedido"]["texto"] = texto
            self.assertTrue(validador.validar_registro(registro), texto)
        # Legitimo nao sobrebloqueia: secao solta, simbolo solto,
        # dimensao com x, lista, medida, versao e arquivo continuam.
        for texto in (
            "Secao \u00a73 item 123 da parede de 3000 mm.",
            "Nota 123 \u2605 456 da parede, versao 1.2.3.",
            "Parede 3000 x 2100 mm, arquivo parede.ifc.",
            "Lista 100, 200, 300 de medidas da parede.",
            "Medida 12345.678 mm e 01310,100 mm de parede.",
        ):
            registro = registro_consentido()
            registro["pedido"]["texto"] = texto
            self.assertEqual(validador.validar_registro(registro), [], texto)

    def test_revisao_769_simbolo_qualquer_e_ditado(self):
        # Rodada das 05:20: a classe estreita de simbolos ainda
        # escondia CEP/cartao/telefone/IP/coordenada/e-mail/dominio
        # com %, =, +, ~, ^, !, ?, $, euro, estrela ou bullet, e o
        # ditado de CPF/CNPJ escapava em maiusculas, com pontuacao
        # em volta, com outro nome de simbolo ou com x. So sintetico.
        for texto in (
            "Documento 123 PONTO 456 PONTO 789 TRACO 00 parede.",
            "Documento 123 - ponto - 456 - ponto - 789 - traco - 00.",
            "Documento 123 dois pontos 456 dois pontos 789 dois pontos 00 parede.",
            "Documento 123 asterisco 456 asterisco 789 asterisco 00.",
            "Documento 123 cerquilha 456 cerquilha 789 cerquilha 00.",
            "Documento 123x456x789x00 pediu parede.",
            "Documento 123 x 456 x 789 x 00 pediu parede.",
            "Empresa 12 igual 345 igual 678 igual 0001 igual 90.",
            "Criar parede no CEP 01310%100.",
            "Criar parede no CEP 01310=100.",
            "Criar parede no CEP 01310\u20ac100.",
            "Criar parede no CEP 01310\u2022100.",
            "Cartao 4111%1111%1111%1111 da parede.",
            "Cartao 4111=1111=1111=1111 da parede.",
            "Ligar 11%98765%4321 sobre a parede.",
            "Ligar (11) 98765%4321 sobre a parede.",
            "Servidor 192%168%10%25 da parede.",
            "Servidor 192\u2022168\u202210\u202225 da parede.",
            "Local -22%123456 -47%123456 da parede.",
            "Enviar para pessoa@exemplo%test a parede.",
            "Ver exemplo%com da parede.",
            "Ver exemplo=com da parede.",
        ):
            registro = registro_consentido()
            registro["pedido"]["texto"] = texto
            self.assertTrue(validador.validar_registro(registro), texto)
        # Legitimo nao sobrebloqueia: dimensao com x de dois grupos,
        # desconto, igualdade solta, prosa com virgula/ponto e
        # virgula antes de "com", medida e versao continuam.
        for texto in (
            "Parede 3000 x 2100 mm, versao 1.2.3, arquivo parede.ifc.",
            "Desconto 10% de 2000 mm na parede.",
            "Item 123=456 da parede de 3000 mm.",
            "Exemplo, com parede de 3000 mm.",
            "Exemplo; com parede de 3000 mm.",
            "Medida 12345.678 mm e 01310,100 mm de parede.",
            "Lista 100, 200, 300 de medidas da parede.",
        ):
            registro = registro_consentido()
            registro["pedido"]["texto"] = texto
            self.assertEqual(validador.validar_registro(registro), [], texto)

    def test_followup_769_letra_solta_entre_grupos(self):
        # Follow-up nomeado do PR #769: letra solta distinta de x
        # entre grupos (123a456a789a00) nao e ditado nem simbolo e
        # escapava do mesmo mecanismo de separador entre grupos.
        # Reproduzido so com sintetico e fechado no mesmo validador:
        # caixa, acento, outro alfabeto, letras distintas por
        # fronteira, espaco/pontuacao em volta e mistura com simbolo
        # ou ditado, tambem em CNPJ, cartao, telefone, CEP, IP e
        # coordenada. Sem ecoar valor.
        for texto in (
            "Documento 123a456a789a00 pediu parede.",
            "Documento 123A456A789A00 pediu parede.",
            "Documento 123z456z789z00 pediu parede.",
            "Documento 123a456b789c00 pediu parede.",
            "Documento 123 a 456 a 789 a 00 pediu parede.",
            "Documento 123a.456a.789a.00 pediu parede.",
            "Documento 123.a456.a789.a00 pediu parede.",
            "Documento 123-a-456-a-789-a-00 pediu parede.",
            "Documento 123\u00e9456\u00e9789\u00e900 pediu parede.",
            "Documento 123\u03b1456\u03b1789\u03b100 pediu parede.",
            "Documento 123\u0431456\u0431789\u043100 pediu parede.",
            "Documento 123\u00b5456\u00b5789\u00b500 pediu parede.",
            "Documento 123.456a789-00 pediu parede.",
            "Documento 123 ponto 456a789a00 pediu parede.",
            "Empresa 12a345a678a0001a00 pediu parede.",
            "Empresa 12 A 345 A 678 A 0001 A 00 pediu parede.",
            "Cartao 4111a1111a1111a1111 da parede.",
            "Cartao 4111 a 1111 a 1111 a 1111 da parede.",
            "Ligar 11a98765a4321 sobre a parede.",
            "Ligar (11) 98765a4321 sobre a parede.",
            "Ligar 11a3456a7890 sobre a parede.",
            "Criar parede no CEP 01310a100.",
            "Criar parede no CEP 01310 a 100.",
            "Servidor 192a168a10a25 da parede.",
            "Servidor 192 a 168 a 10 a 25 da parede.",
            "Local -22a123456 -47a123456 da parede.",
            # Mistura colada de x com outra letra/simbolo em IP e
            # coordenada (revisor): o x so e dimensao quando todos
            # os separadores sao x.
            "Servidor 192x168a10a25 da parede.",
            "Servidor 192a168x10a25 da parede.",
            "Servidor 192.168x10.25 da parede.",
            "Local -22x123456 -47a123456 da parede.",
            "Local -22a123456 -47x123456 da parede.",
            # Mistura espacada de x com outra letra/simbolo em IP
            # (revisor rodada 07:20): ao menos dois separadores que
            # nao sao x; faixa/lista de dimensoes tem so um, ou
            # virgula/ponto e virgula de lista.
            "Servidor 192 x 168 a 10 a 25 da parede.",
            "Servidor 192 a 168 x 10 a 25 da parede.",
            "Servidor 192.168 x 10.25 da parede.",
            "Servidor 192 x 168.10.25 da parede.",
            "Servidor 192 X 168 A 10 A 25 da parede.",
            # Ponto/virgula colados na letra solta em CEP, cartao e
            # telefone: a exclusao vale so sem letra (medida/lista).
            "Criar parede no CEP 01310.a100.",
            "Criar parede no CEP 01310a,100.",
            "Cartao 4111,a1111a1111a1111 da parede.",
            "Ligar 11,a98765a4321 sobre a parede.",
            # Revisor rodada 08:05: letra solta colada na borda,
            # glifo unico que o NFKC expande para varias letras e
            # coordenada com x nos dois separadores internos.
            "Documento a123a456a789a00 pediu parede.",
            "Documento 123a456a789a00a pediu parede.",
            "Documento a123.456.789-00 pediu parede.",
            "Documento 123.456.789-00a pediu parede.",
            "Documento a12345678900 pediu parede.",
            "Documento 12345678900a pediu parede.",
            "Empresa a12345678000100 pediu parede.",
            "Cartao a4111111111111111 da parede.",
            "Cartao 4111111111111111a da parede.",
            "Criar parede no CEP a01310-100.",
            "Documento 123\u216b456\u216b789\u216b00 pediu parede.",
            "Documento 123\ufb00456\ufb00789\ufb0000 pediu parede.",
            "Documento 123\u339c456\u339c789\u339c00 pediu parede.",
            "Local -22x123456 -47x123456 da parede.",
            "Local -22 x 123456 -47 x 123456 da parede.",
            "Local -22x123456a-47x123456 da parede.",
        ):
            registro = registro_consentido()
            registro["pedido"]["texto"] = texto
            erros = validador.validar_registro(registro)
            self.assertTrue(erros, texto)
            self.assertNotIn("123a456", " ".join(erros), texto)
        # Legitimo nao sobrebloqueia: dimensao com x (inclusive
        # quatro grupos), medida, versao, arquivo, perfil, sala,
        # lote, eixo, codigo alfanumerico, unidade e lista continuam.
        # Palavra inteira ou duas letras entre grupos (mm, de, por)
        # nao vira separador.
        for texto in (
            "Parede de 3000 mm por 2100 mm, versao 1.2.3, "
            "arquivo parede.ifc.",
            "Medida 12345.678 mm e 01310,100 mm de parede.",
            "Parede 1200x800 mm e secao 100x100x5 mm.",
            "Dimensao 100x200x300x400 mm da parede.",
            "Parede 3000 x 2100 mm, arquivo parede.ifc.",
            "Perfil W150x13 e tubo de 50mm na parede.",
            "Sala 101 a 102, lote 12a, quadra 34b, nivel 2b.",
            "Eixo 1a 2b 3c e pilar P12a da parede.",
            "Codigo 123abc456 e referencia a123b456 da parede.",
            "Item 123 de 456 pecas, turma 1a serie.",
            "Area 25m2, volume 3m3, escala 1:50, raio 2r.",
            "Lista 100, 200, 300 de medidas da parede.",
            "Medidas 12345 mm, 678 mm de parede.",
            "Trecho 10 a 20 metros de parede.",
            "Parede 100x200, 300x400 mm e 100x200 e 300x400 mm.",
            "Parede 100x200 a 300x400 mm, lista 100x200;300x400.",
            "Parede 100 x 200 a 300 x 400 mm, 100 x 200 e "
            "300 x 400 mm.",
            "Parede 100 x 200, 300 x 400 mm; 100 x 200. "
            "300 x 400 mm.",
            "Lista 4111, 1111, 1111, 1111 pecas da parede.",
            "Codigo a123456789 e referencia abc12345678900 parede.",
            "Parede 3000\u339c por 2100\u339c, eixo \u216b da parede.",
            "Parede 100\uff58200\uff58300\uff58400 mm da parede.",
        ):
            registro = registro_consentido()
            registro["pedido"]["texto"] = texto
            self.assertEqual(validador.validar_registro(registro), [], texto)

    def test_followup_162_mistura_palavra_e_reagrupamento(self):
        # Follow-up sintético: IP com um separador espaçado não-x em
        # contexto de rede, palavras entre grupos e CPF/CNPJ reagrupados.
        for texto in (
            "Servidor 192 x 168 a 10 x 25 da rede.",
            "Servidor 192 a 168 x 10 x 25 da rede.",
            "Documento 123 de 456 de 789 de 00 pediu parede.",
            "Documento 123 mm 456 mm 789 mm 00 pediu parede.",
            "Documento 12.3456.789.00 pediu parede.",
            "Documento 12-345-6789-00 pediu parede.",
            "Empresa 1.234.5678.9012.34 pediu parede.",
        ):
            registro = registro_consentido()
            registro["pedido"]["texto"] = texto
            erros = validador.validar_registro(registro)
            self.assertTrue(erros, texto)
            junto = " ".join(erros)
            self.assertNotIn("123 de 456", junto)
            self.assertNotIn("192 x 168", junto)

        # Controles: faixa de dimensões, dimensões com x, lista, medida
        # e trecho comum não podem ser sobrebloqueados.
        for texto in (
            "Parede 100 x 200 a 300 x 400 mm.",
            "Parede 100x200x300x400 mm.",
            "Item 123 de 456 pecas.",
            "Medida 12345.678 mm e 01310,100 mm.",
            "Trecho 10 a 20 metros de parede.",
        ):
            registro = registro_consentido()
            registro["pedido"]["texto"] = texto
            self.assertEqual(validador.validar_registro(registro), [], texto)

    def test_followup_787_revisor_palavra_octeto_reagrupamento(self):
        # Correcao do revisor: palavra com pontuacao em volta, palavra
        # em cartao/telefone/IP, mistura um nao-x por octeto valido
        # sem unidade e reagrupamento de qualquer tamanho de grupo.
        for texto in (
            "192 x 168 a 10 x 25",
            "192 palavra 168 palavra 10 palavra 25",
            "192 x 168 ponto 10 x 25 da rede.",
            "Documento 123 (mm) 456 (mm) 789 (mm) 00 pediu.",
            "Documento 123 mm. 456 mm. 789 mm. 00 pediu.",
            "Documento 123 m_m 456 m_m 789 m_m 00 pediu.",
            "Cartao 4111 mm 1111 mm 1111 mm 1111 pediu.",
            "Cartao 4111 de 1111 de 1111 de 1111 pediu.",
            "Documento 1234567.8901 pediu.",
            "Documento 12,3456,789,00 pediu.",
            "Documento 12 (mm) 3456 (mm) 789 (mm) 00 pediu.",
            "a12.3456.789.00 pediu.",
        ):
            registro = registro_consentido()
            registro["pedido"]["texto"] = texto
            self.assertTrue(validador.validar_registro(registro), texto)
        for texto in (
            "Parede 100 x 200 a 300 x 400 mm.",
            "Parede 100 x 20 a 30 x 40 mm.",
            "Medidas 1234 x 567 x 8901 mm.",
            "Dimensao 10 por 20 por 30 por 40 cm.",
            "Lista 12, 3456, 789, 00 pecas.",
            "Data 18/12/2026 hora 09:05:30.",
            "Versao 1.2.3 do modelo.",
            "Prosa 12 salas e 34 quartos.",
            "Medida 12345,678901 mm.",
        ):
            registro = registro_consentido()
            registro["pedido"]["texto"] = texto
            self.assertEqual(validador.validar_registro(registro), [], texto)

    def test_followup_787_revisor_frase_repetida(self):
        # Correcao do revisor (rodada 11:35): frase de duas palavras
        # repetida identica entre grupos e palavra com virgula
        # espacada repetida tambem sao separador disfarcado.
        for texto in (
            "192 foo bar 168 foo bar 10 foo bar 25",
            "Documento 123 foo bar 456 foo bar 789 foo bar 01 pediu.",
            "Cartao 4111 foo bar 1111 foo bar 1111 foo bar 1111 pediu.",
            "Telefone 11 foo bar 98765 foo bar 4321 pediu.",
            "Documento 1234 foo bar 5678 foo bar 901 pediu.",
            "Documento 1234 foo, 5678 foo, 901 pediu.",
        ):
            registro = registro_consentido()
            registro["pedido"]["texto"] = texto
            self.assertTrue(validador.validar_registro(registro), texto)
        for texto in (
            "Foram 1234 itens e 5678 pecas e 901 caixas da parede.",
            "Dimensao 10 por 20 por 30 por 40 cm.",
            "Lista 12, 3456, 789, 00 pecas.",
            "Prosa 12 salas e 34 quartos.",
        ):
            registro = registro_consentido()
            registro["pedido"]["texto"] = texto
            self.assertEqual(validador.validar_registro(registro), [], texto)

    def test_followup_787_revisor_frase_pontuacao_alfanumerico(self):
        # Correcao do revisor (rodada 12:05): frase repetida com
        # pontuacao interna entre as palavras, token alfanumerico
        # repetido e frase curta numa fronteira so de reagrupamento
        # em dois grupos tambem sao separador disfarcado.
        for texto in (
            "Documento 123 foo/bar 456 foo/bar 789 foo/bar 01 pediu.",
            "Documento 123 foo, bar 456 foo, bar 789 foo, bar 01 pediu.",
            "Documento 123 foo.bar 456 foo.bar 789 foo.bar 01 pediu.",
            "Documento 1234 foo1 5678 foo1 901 pediu.",
            "Documento 1234 1foo 5678 1foo 901 pediu.",
            "Documento 123 foo_1 456 foo_1 789 foo_1 01 pediu.",
            "Documento 1234567 foo bar 8901 pediu.",
            "Empresa 1234567 foo bar 8901234 pediu.",
            "Cartao 41111111 foo bar 11111111 pediu.",
            "192 foo/bar 168 foo/bar 10 foo/bar 25",
        ):
            registro = registro_consentido()
            registro["pedido"]["texto"] = texto
            self.assertTrue(validador.validar_registro(registro), texto)
        for texto in (
            "Foram 1234 itens, pecas 5678 caixas, portas 901 da parede.",
            "Prosa 1234567 itens da parede nova e 8901 pecas soltas.",
            "Lista 1234567 itens, 8901 pecas no patio.",
            "Dimensao 10 mm 20 mm 30 mm.",
            "Lista 12, 3456, 789, 00 pecas.",
        ):
            registro = registro_consentido()
            registro["pedido"]["texto"] = texto
            self.assertEqual(validador.validar_registro(registro), [], texto)

    def test_followup_787_revisor_frase_acento_divergente(self):
        # Correcao do revisor (rodada 12:35): frase repetida com
        # acento divergente numa fronteira tambem e separador
        # disfarcado; a comparacao ignora diacriticos.
        for texto in (
            "Documento 123 foo b\u00e1r 456 foo bar 789 foo bar 01 pediu.",
            "Documento 123 f\u00f3o bar 456 foo bar 789 foo bar 01 pediu.",
            "Empresa 12 foo b\u00e1r 345 foo bar 678 foo bar 9012 foo bar 34 pediu.",
            "Cartao 1234 foo b\u00e1r 5678 foo bar 9012 foo bar 3456 pediu.",
            "192 foo b\u00e1r 168 foo bar 10 foo bar 25",
        ):
            registro = registro_consentido()
            registro["pedido"]["texto"] = texto
            self.assertTrue(validador.validar_registro(registro), texto)
        for texto in (
            "Foram 1234 pe\u00e7as e 5678 caixas e 901 itens no patio.",
            "Prosa 1234567 itens da parede nova e 8901 pecas soltas.",
            "Dimensao 1200 x 800 mm.",
        ):
            registro = registro_consentido()
            registro["pedido"]["texto"] = texto
            self.assertEqual(validador.validar_registro(registro), [], texto)

    def test_followup_787_revisor_frase_fronteira_divergente(self):
        # Correcao do revisor (rodada 13:50): frase repetida com uma
        # fronteira divergente proxima da maioria (ordem trocada,
        # plural, letra dobrada, palavra extra/ausente ou frase
        # colada) tambem e separador disfarcado.
        for texto in (
            "Documento 123 foo bar 456 bar foo 789 foo bar 01 pediu.",
            "Documento 123 foo bars 456 foo bar 789 foo bar 01 pediu.",
            "Documento 123 foo barr 456 foo bar 789 foo bar 01 pediu.",
            "Documento 123 foo bar baz 456 foo bar 789 foo bar 01 pediu.",
            "Documento 123 foo 456 foo bar 789 foo bar 01 pediu.",
            "Documento 123 foobar 456 foo bar 789 foo bar 01 pediu.",
            "Documento 123 foo_bar 456 foo-bar 789 foo bar 01 pediu.",
            "Documento 1234 foo bar 5678 bar foo 901 pediu.",
            "Telefone 11 foo bar 98765 bar foo 4321 pediu.",
            "192 foo bar baz 168 foo bar 10 foo bar 25",
        ):
            registro = registro_consentido()
            registro["pedido"]["texto"] = texto
            self.assertTrue(validador.validar_registro(registro), texto)
        for texto in (
            "Foram 1234 itens e 5678 pecas e 901 caixas da parede.",
            "Foram 1234 caixas grandes 5678 caixas pequenas 901 pecas.",
            "Foram 1234 itens da parede 5678 pecas da parede 901 caixas.",
            "Lotes 1234 lote1 5678 lote2 901 caixas no patio.",
            "Dimensao 1200 x 800 mm.",
            "Lista 12, 3456, 789, 00 pecas.",
        ):
            registro = registro_consentido()
            registro["pedido"]["texto"] = texto
            self.assertEqual(validador.validar_registro(registro), [], texto)

    def test_followup_787_revisor_duas_fronteiras_divergentes(self):
        # Correcao do revisor (rodada 14:20, drenagem pos-gitleaks):
        # duas fronteiras divergentes de formas distintas, cada uma
        # proxima da frase de referencia, tambem sao separador.
        for texto in (
            "Documento 123 foo barr 456 foo baar 789 foo bar 01 pediu.",
            "Documento 123 foobar 456 foobar 789 foo bar 01 pediu.",
            "Documento 123 foo bar baz 456 foo bar qux 789 foo bar 01 pediu.",
            "Documento 123 foo 456 bar 789 foo bar 01 pediu.",
            "Cartao 1234 foo barr 5678 foo baar 9012 foo bar 3456 pediu.",
            "192 foo barr 168 foo baar 10 foo bar 25",
        ):
            registro = registro_consentido()
            registro["pedido"]["texto"] = texto
            self.assertTrue(validador.validar_registro(registro), texto)
        for texto in (
            "Foram 1234 itens e 5678 pecas e 901 caixas da parede.",
            "Foram 1234 caixas grandes 5678 caixas pequenas 901 pecas.",
            "Foram 1234 itens da parede 5678 pecas da parede 901 caixas.",
            "Dimensao 1200 x 800 mm.",
            "Lista 12, 3456, 789, 00 pecas.",
        ):
            registro = registro_consentido()
            registro["pedido"]["texto"] = texto
            self.assertEqual(validador.validar_registro(registro), [], texto)

    def test_produtor_watchdog_0505_dominio_nu_tld_restante(self):
        # Produtor watchdog 05:05: a lista estreita de TLDs do
        # dominio nu era a brecha; TLD generico, setorial e de pais
        # fora dela, subdominio, caixa alta e separador ofuscado
        # (colchetes/parenteses, ponto espacado) recusam no mesmo
        # validador, so com sintentico. Arquivo do fluxo, versao,
        # dimensao, medida e prosa com ponto com nao sobrebloqueiam.
        for texto in (
            "Ver exemplo.xyz da parede.",
            "Ver exemplo.store da parede.",
            "Ver exemplo.cloud da parede.",
            "Ver exemplo.blog da parede.",
            "Ver exemplo.me da parede.",
            "Ver exemplo.tv da parede.",
            "Ver exemplo.cc da parede.",
            "Ver exemplo.us da parede.",
            "Ver exemplo.uk da parede.",
            "Ver exemplo.email da parede.",
            "Ver exemplo.name da parede.",
            "Ver exemplo.pro da parede.",
            "Ver exemplo.biz da parede.",
            "Ver exemplo.mobi da parede.",
            "Ver sub.exemplo.xyz da parede.",
            "Ver exemplo.XYZ da parede.",
            "Ver exemplo[.]xyz da parede.",
            "Ver exemplo(dot)store da parede.",
            "Ver exemplo (ponto) cloud da parede.",
            "Ver exemplo . xyz da parede.",
            "Ver exemplo . com da parede.",
            "Ver exemplo.archi da parede.",
            "Ver exemplo.construction da parede.",
            "Ver exemplo.xn--p1ai da parede.",
            "Ver exemplo.local da parede.",
            "Ver exemplo.internal da parede.",
            "Ver exemplo.onion da parede.",
        ):
            registro = registro_consentido()
            registro["pedido"]["texto"] = texto
            self.assertTrue(validador.validar_registro(registro), texto)
        for texto in (
            "Arquivo parede.ifc da parede.",
            "Modelo parede.rvt, script.py, nota.md e dados.json.",
            "Versao 1.2.3 do modelo da parede.",
            "Parede 3000 x 2100 mm da parede.",
            "Marcar ponto com a parede.",
            "Criar parede. Com cota de 3000 mm.",
            "Medida 12345.678 mm e 0,15 m da parede.",
            "Arquivo parede . ifc da parede.",
        ):
            registro = registro_consentido()
            registro["pedido"]["texto"] = texto
            self.assertEqual(validador.validar_registro(registro), [], texto)

    def test_revisao_825_watchdog_0505_variantes_restantes(self):
        # Revisao 825: TLD generico/setorial restante (guru/expert/
        # works/host/page/wiki e afins) e de pais (am/do/to), espaco
        # so antes do ponto, ponto repetido espacado, TLD entre
        # colchetes colados e ponto+espaco com TLD que nao e palavra
        # recusam no mesmo validador, so com sintetico. Arquivo do
        # fluxo (zip/mov/py/md/ifc), frase seguinte com palavra TLD
        # e parentese espacado nao sobrebloqueiam.
        for texto in (
            "Ver exemplo.guru da parede.",
            "Ver exemplo.expert da parede.",
            "Ver exemplo.works da parede.",
            "Ver exemplo.host da parede.",
            "Ver exemplo.page da parede.",
            "Ver exemplo.wiki da parede.",
            "Ver exemplo.guide da parede.",
            "Ver exemplo.help da parede.",
            "Ver exemplo.support da parede.",
            "Ver exemplo.care da parede.",
            "Ver exemplo.foo da parede.",
            "Ver exemplo.new da parede.",
            "Ver exemplo.day da parede.",
            "Ver exemplo.one da parede.",
            "Ver exemplo.now da parede.",
            "Ver exemplo.run da parede.",
            "Ver exemplo.win da parede.",
            "Ver exemplo.best da parede.",
            "Ver exemplo.glass da parede.",
            "Ver exemplo.furniture da parede.",
            "Ver exemplo.lighting da parede.",
            "Ver exemplo.plumbing da parede.",
            "Ver exemplo.repair da parede.",
            "Ver exemplo.tools da parede.",
            "Ver exemplo.equipment da parede.",
            "Ver exemplo.contractors da parede.",
            "Ver exemplo.am da parede.",
            "Ver exemplo.do da parede.",
            "Ver exemplo.to da parede.",
            "Ver exemplo .xyz da parede.",
            "Ver exemplo .com da parede.",
            "Ver exemplo . . xyz da parede.",
            "Ver exemplo.. xyz da parede.",
            "Ver exemplo ..xyz da parede.",
            "Ver exemplo[xyz] da parede.",
            "Ver exemplo(xyz) da parede.",
            "Ver exemplo{online} da parede.",
            "Ver exemplo<store> da parede.",
            "Ver exemplo. xyz da parede.",
            "Ver exemplo. cc da parede.",
            "Ver exemplo. tv da parede.",
        ):
            registro = registro_consentido()
            registro["pedido"]["texto"] = texto
            self.assertTrue(validador.validar_registro(registro), texto)
        for texto in (
            "Arquivo pacote.zip e video.mov da parede.",
            "Modelo parede.rvt, script.py, nota.md e dados.json.",
            "Criar parede. Com cota de 3000 mm.",
            "Criar parede. Online depois da cota.",
            "Aula (online) da parede.",
            "Marcar ponto com a parede.",
            "Versao 1.2.3 do modelo da parede.",
            "Medida 12345.678 mm e 0,15 m da parede.",
        ):
            registro = registro_consentido()
            registro["pedido"]["texto"] = texto
            self.assertEqual(validador.validar_registro(registro), [], texto)

    def test_revisao_825_watchdog_0535_rotulo_final_generico(self):
        # Reconciliacao 05:35 do PR #825: enumerar TLD nao fecha a
        # classe; sondagem sintetica reproduziu TLD real fora da
        # lista (abc/ads/africa/amazon/android/apple/arte/aws/
        # azure/band/casa/data/docs/dot/drive/free/gift/globo/
        # here/hot/ice/inc/ing/ltda/med/meet/meme/office/open/
        # orange/pay/pin/prime/quest/rest/rio/room/safe/search/
        # sky/smart/song/sony/spot/star/talk/target/tickets/
        # total/viva/vivo/wales/you/zero e afins) passando verde
        # com ponto colado. Com separador de ponto, simbolo que
        # nao e prosa/atribuicao ou colchete colado, o rotulo
        # final generico recusa, inclusive leet, acento,
        # homoglifo e letra separada; extensao de arquivo do
        # fluxo (dwg/dxf/pdf/csv/png/xlsx/skp/blend/js/ts/css/
        # html/xml/yaml/tar/gz/docx/java/map e afins), versao,
        # abreviatura com ponto+espaco, frase seguinte, barra/
        # hifen/underline de prosa, placeholder e atribuicao nao
        # sobrebloqueiam. Barra/hifen/underline/ponto+espaco com
        # TLD palavra seguem ambiguos para a revisao humana.
        for texto in (
            "Ver exemplo.abc da parede.",
            "Ver exemplo.ads da parede.",
            "Ver exemplo.africa da parede.",
            "Ver exemplo.amazon da parede.",
            "Ver exemplo.android da parede.",
            "Ver exemplo.apple da parede.",
            "Ver exemplo.arte da parede.",
            "Ver exemplo.aws da parede.",
            "Ver exemplo.azure da parede.",
            "Ver exemplo.band da parede.",
            "Ver exemplo.berlin da parede.",
            "Ver exemplo.bet da parede.",
            "Ver exemplo.book da parede.",
            "Ver exemplo.bot da parede.",
            "Ver exemplo.box da parede.",
            "Ver exemplo.bradesco da parede.",
            "Ver exemplo.cal da parede.",
            "Ver exemplo.call da parede.",
            "Ver exemplo.car da parede.",
            "Ver exemplo.casa da parede.",
            "Ver exemplo.case da parede.",
            "Ver exemplo.ceo da parede.",
            "Ver exemplo.channel da parede.",
            "Ver exemplo.chrome da parede.",
            "Ver exemplo.cpa da parede.",
            "Ver exemplo.data da parede.",
            "Ver exemplo.deal da parede.",
            "Ver exemplo.dell da parede.",
            "Ver exemplo.delta da parede.",
            "Ver exemplo.dhl da parede.",
            "Ver exemplo.diy da parede.",
            "Ver exemplo.docs da parede.",
            "Ver exemplo.dot da parede.",
            "Ver exemplo.drive da parede.",
            "Ver exemplo.dubai da parede.",
            "Ver exemplo.eat da parede.",
            "Ver exemplo.esq da parede.",
            "Ver exemplo.eus da parede.",
            "Ver exemplo.fan da parede.",
            "Ver exemplo.fast da parede.",
            "Ver exemplo.fedex da parede.",
            "Ver exemplo.ferrari da parede.",
            "Ver exemplo.final da parede.",
            "Ver exemplo.fire da parede.",
            "Ver exemplo.fit da parede.",
            "Ver exemplo.ford da parede.",
            "Ver exemplo.fox da parede.",
            "Ver exemplo.free da parede.",
            "Ver exemplo.gal da parede.",
            "Ver exemplo.gay da parede.",
            "Ver exemplo.gdn da parede.",
            "Ver exemplo.gift da parede.",
            "Ver exemplo.giving da parede.",
            "Ver exemplo.globo da parede.",
            "Ver exemplo.gmail da parede.",
            "Ver exemplo.goo da parede.",
            "Ver exemplo.goog da parede.",
            "Ver exemplo.google da parede.",
            "Ver exemplo.gop da parede.",
            "Ver exemplo.got da parede.",
            "Ver exemplo.grocery da parede.",
            "Ver exemplo.hamburg da parede.",
            "Ver exemplo.hangout da parede.",
            "Ver exemplo.here da parede.",
            "Ver exemplo.hiv da parede.",
            "Ver exemplo.hot da parede.",
            "Ver exemplo.hotmail da parede.",
            "Ver exemplo.hsbc da parede.",
            "Ver exemplo.ibm da parede.",
            "Ver exemplo.ice da parede.",
            "Ver exemplo.ieee da parede.",
            "Ver exemplo.imdb da parede.",
            "Ver exemplo.inc da parede.",
            "Ver exemplo.ing da parede.",
            "Ver exemplo.intel da parede.",
            "Ver exemplo.ipiranga da parede.",
            "Ver exemplo.ist da parede.",
            "Ver exemplo.istanbul da parede.",
            "Ver exemplo.itau da parede.",
            "Ver exemplo.itv da parede.",
            "Ver exemplo.jaguar da parede.",
            "Ver exemplo.jeep da parede.",
            "Ver exemplo.jetzt da parede.",
            "Ver exemplo.jio da parede.",
            "Ver exemplo.jot da parede.",
            "Ver exemplo.joy da parede.",
            "Ver exemplo.juegos da parede.",
            "Ver exemplo.kiwi da parede.",
            "Ver exemplo.koeln da parede.",
            "Ver exemplo.kosher da parede.",
            "Ver exemplo.krd da parede.",
            "Ver exemplo.kred da parede.",
            "Ver exemplo.kyoto da parede.",
            "Ver exemplo.lat da parede.",
            "Ver exemplo.latino da parede.",
            "Ver exemplo.lds da parede.",
            "Ver exemplo.lego da parede.",
            "Ver exemplo.lexus da parede.",
            "Ver exemplo.lgbt da parede.",
            "Ver exemplo.lifestyle da parede.",
            "Ver exemplo.like da parede.",
            "Ver exemplo.llc da parede.",
            "Ver exemplo.llp da parede.",
            "Ver exemplo.locker da parede.",
            "Ver exemplo.loft da parede.",
            "Ver exemplo.london da parede.",
            "Ver exemplo.lotto da parede.",
            "Ver exemplo.ltda da parede.",
            "Ver exemplo.madrid da parede.",
            "Ver exemplo.makeup da parede.",
            "Ver exemplo.man da parede.",
            "Ver exemplo.mango da parede.",
            "Ver exemplo.marriott da parede.",
            "Ver exemplo.med da parede.",
            "Ver exemplo.meet da parede.",
            "Ver exemplo.melbourne da parede.",
            "Ver exemplo.meme da parede.",
            "Ver exemplo.miami da parede.",
            "Ver exemplo.microsoft da parede.",
            "Ver exemplo.mini da parede.",
            "Ver exemplo.mint da parede.",
            "Ver exemplo.mit da parede.",
            "Ver exemplo.mlb da parede.",
            "Ver exemplo.mls da parede.",
            "Ver exemplo.mma da parede.",
            "Ver exemplo.moi da parede.",
            "Ver exemplo.mormon da parede.",
            "Ver exemplo.moscow da parede.",
            "Ver exemplo.moto da parede.",
            "Ver exemplo.movistar da parede.",
            "Ver exemplo.mutual da parede.",
            "Ver exemplo.nba da parede.",
            "Ver exemplo.nec da parede.",
            "Ver exemplo.netbank da parede.",
            "Ver exemplo.netflix da parede.",
            "Ver exemplo.next da parede.",
            "Ver exemplo.nexus da parede.",
            "Ver exemplo.nfl da parede.",
            "Ver exemplo.ngo da parede.",
            "Ver exemplo.nhk da parede.",
            "Ver exemplo.nico da parede.",
            "Ver exemplo.nike da parede.",
            "Ver exemplo.nikon da parede.",
            "Ver exemplo.nissan da parede.",
            "Ver exemplo.nokia da parede.",
            "Ver exemplo.norton da parede.",
            "Ver exemplo.nowruz da parede.",
            "Ver exemplo.nowtv da parede.",
            "Ver exemplo.nra da parede.",
            "Ver exemplo.nrw da parede.",
            "Ver exemplo.ntt da parede.",
            "Ver exemplo.nyc da parede.",
            "Ver exemplo.obi da parede.",
            "Ver exemplo.off da parede.",
            "Ver exemplo.office da parede.",
            "Ver exemplo.ollo da parede.",
            "Ver exemplo.omega da parede.",
            "Ver exemplo.ong da parede.",
            "Ver exemplo.onl da parede.",
            "Ver exemplo.ooo da parede.",
            "Ver exemplo.open da parede.",
            "Ver exemplo.oracle da parede.",
            "Ver exemplo.orange da parede.",
            "Ver exemplo.origins da parede.",
            "Ver exemplo.osaka da parede.",
            "Ver exemplo.ott da parede.",
            "Ver exemplo.ovh da parede.",
            "Ver exemplo.paris da parede.",
            "Ver exemplo.pars da parede.",
            "Ver exemplo.pay da parede.",
            "Ver exemplo.photography da parede.",
            "Ver exemplo.pid da parede.",
            "Ver exemplo.pin da parede.",
            "Ver exemplo.ping da parede.",
            "Ver exemplo.pioneer da parede.",
            "Ver exemplo.place da parede.",
            "Ver exemplo.pnc da parede.",
            "Ver exemplo.politie da parede.",
            "Ver exemplo.praxi da parede.",
            "Ver exemplo.prime da parede.",
            "Ver exemplo.prod da parede.",
            "Ver exemplo.prof da parede.",
            "Ver exemplo.progressive da parede.",
            "Ver exemplo.pru da parede.",
            "Ver exemplo.pwc da parede.",
            "Ver exemplo.quest da parede.",
            "Ver exemplo.raid da parede.",
            "Ver exemplo.realestate da parede.",
            "Ver exemplo.realtor da parede.",
            "Ver exemplo.redumbrella da parede.",
            "Ver exemplo.reit da parede.",
            "Ver exemplo.ren da parede.",
            "Ver exemplo.rest da parede.",
            "Ver exemplo.rexroth da parede.",
            "Ver exemplo.rich da parede.",
            "Ver exemplo.ricoh da parede.",
            "Ver exemplo.ril da parede.",
            "Ver exemplo.rio da parede.",
            "Ver exemplo.rmit da parede.",
            "Ver exemplo.rocher da parede.",
            "Ver exemplo.rogers da parede.",
            "Ver exemplo.room da parede.",
            "Ver exemplo.rsvp da parede.",
            "Ver exemplo.ruhr da parede.",
            "Ver exemplo.rwe da parede.",
            "Ver exemplo.ryukyu da parede.",
            "Ver exemplo.saarland da parede.",
            "Ver exemplo.safe da parede.",
            "Ver exemplo.safety da parede.",
            "Ver exemplo.sakura da parede.",
            "Ver exemplo.samsclub da parede.",
            "Ver exemplo.samsung da parede.",
            "Ver exemplo.sandvik da parede.",
            "Ver exemplo.sanofi da parede.",
            "Ver exemplo.sap da parede.",
            "Ver exemplo.sarl da parede.",
            "Ver exemplo.sas da parede.",
            "Ver exemplo.save da parede.",
            "Ver exemplo.saxo da parede.",
            "Ver exemplo.sbi da parede.",
            "Ver exemplo.sbs da parede.",
            "Ver exemplo.scb da parede.",
            "Ver exemplo.schmidt da parede.",
            "Ver exemplo.scholarships da parede.",
            "Ver exemplo.schwarz da parede.",
            "Ver exemplo.scot da parede.",
            "Ver exemplo.search da parede.",
            "Ver exemplo.seat da parede.",
            "Ver exemplo.secure da parede.",
            "Ver exemplo.seek da parede.",
            "Ver exemplo.sener da parede.",
            "Ver exemplo.seven da parede.",
            "Ver exemplo.sew da parede.",
            "Ver exemplo.sfr da parede.",
            "Ver exemplo.sharp da parede.",
            "Ver exemplo.shaw da parede.",
            "Ver exemplo.shell da parede.",
            "Ver exemplo.shia da parede.",
            "Ver exemplo.shiksha da parede.",
            "Ver exemplo.showtime da parede.",
            "Ver exemplo.silk da parede.",
            "Ver exemplo.sina da parede.",
            "Ver exemplo.skin da parede.",
            "Ver exemplo.sky da parede.",
            "Ver exemplo.skype da parede.",
            "Ver exemplo.sling da parede.",
            "Ver exemplo.smart da parede.",
            "Ver exemplo.smile da parede.",
            "Ver exemplo.sncf da parede.",
            "Ver exemplo.softbank da parede.",
            "Ver exemplo.song da parede.",
            "Ver exemplo.sony da parede.",
            "Ver exemplo.spot da parede.",
            "Ver exemplo.srl da parede.",
            "Ver exemplo.stada da parede.",
            "Ver exemplo.staples da parede.",
            "Ver exemplo.star da parede.",
            "Ver exemplo.statebank da parede.",
            "Ver exemplo.statefarm da parede.",
            "Ver exemplo.stockholm da parede.",
            "Ver exemplo.suzuki da parede.",
            "Ver exemplo.swatch da parede.",
            "Ver exemplo.swiss da parede.",
            "Ver exemplo.sydney da parede.",
            "Ver exemplo.tab da parede.",
            "Ver exemplo.taipei da parede.",
            "Ver exemplo.talk da parede.",
            "Ver exemplo.target da parede.",
            "Ver exemplo.tatar da parede.",
            "Ver exemplo.temasek da parede.",
            "Ver exemplo.teva da parede.",
            "Ver exemplo.thd da parede.",
            "Ver exemplo.tiaa da parede.",
            "Ver exemplo.tickets da parede.",
            "Ver exemplo.tiffany da parede.",
            "Ver exemplo.tirol da parede.",
            "Ver exemplo.tix da parede.",
            "Ver exemplo.tmall da parede.",
            "Ver exemplo.toray da parede.",
            "Ver exemplo.toshiba da parede.",
            "Ver exemplo.total da parede.",
            "Ver exemplo.toyota da parede.",
            "Ver exemplo.travelers da parede.",
            "Ver exemplo.tui da parede.",
            "Ver exemplo.tunes da parede.",
            "Ver exemplo.tushu da parede.",
            "Ver exemplo.tvs da parede.",
            "Ver exemplo.ubank da parede.",
            "Ver exemplo.ubs da parede.",
            "Ver exemplo.uconnect da parede.",
            "Ver exemplo.unicom da parede.",
            "Ver exemplo.uol da parede.",
            "Ver exemplo.ups da parede.",
            "Ver exemplo.vana da parede.",
            "Ver exemplo.vanguard da parede.",
            "Ver exemplo.verisign da parede.",
            "Ver exemplo.versicherung da parede.",
            "Ver exemplo.viajes da parede.",
            "Ver exemplo.vig da parede.",
            "Ver exemplo.viking da parede.",
            "Ver exemplo.virgin da parede.",
            "Ver exemplo.visa da parede.",
            "Ver exemplo.viva da parede.",
            "Ver exemplo.vivo da parede.",
            "Ver exemplo.vlaanderen da parede.",
            "Ver exemplo.volkswagen da parede.",
            "Ver exemplo.volvo da parede.",
            "Ver exemplo.vuelos da parede.",
            "Ver exemplo.wales da parede.",
            "Ver exemplo.walmart da parede.",
            "Ver exemplo.walter da parede.",
            "Ver exemplo.wang da parede.",
            "Ver exemplo.wanggou da parede.",
            "Ver exemplo.weatherchannel da parede.",
            "Ver exemplo.weber da parede.",
            "Ver exemplo.wed da parede.",
            "Ver exemplo.weibo da parede.",
            "Ver exemplo.weir da parede.",
            "Ver exemplo.whoswho da parede.",
            "Ver exemplo.wien da parede.",
            "Ver exemplo.williamhill da parede.",
            "Ver exemplo.windows da parede.",
            "Ver exemplo.winners da parede.",
            "Ver exemplo.xbox da parede.",
            "Ver exemplo.xerox da parede.",
            "Ver exemplo.xfinity da parede.",
            "Ver exemplo.xin da parede.",
            "Ver exemplo.yachts da parede.",
            "Ver exemplo.yahoo da parede.",
            "Ver exemplo.yamaxun da parede.",
            "Ver exemplo.yandex da parede.",
            "Ver exemplo.yodobashi da parede.",
            "Ver exemplo.yokohama da parede.",
            "Ver exemplo.you da parede.",
            "Ver exemplo.youtube da parede.",
            "Ver exemplo.yun da parede.",
            "Ver exemplo.zappos da parede.",
            "Ver exemplo.zara da parede.",
            "Ver exemplo.zero da parede.",
            "Ver exemplo.zuerich da parede.",
            "Ver exemplo[.]abc da parede.",
            "Ver exemplo . abc da parede.",
            "Ver exemplo .abc da parede.",
            "Ver exemplo.. abc da parede.",
            "Ver exemplo[abc] da parede.",
            "Ver exemplo(abc) da parede.",
            "Ver exemplo{abc} da parede.",
            "Ver exemplo<abc> da parede.",
            "Ver exemplo*abc da parede.",
            "Ver exemplo#abc da parede.",
            "Ver exemplo@abc da parede.",
            "Ver exemplo\u00b7abc da parede.",
            "Ver exemplo\u2022abc da parede.",
            "Ver exemplo\u00a7abc da parede.",
            "Ver exemplo/abc da parede.",
            "Ver exemplo-abc da parede.",
            "Ver exemplo_abc da parede.",
            "Ver exemplo. abc da parede.",
            "Ver exemplo. ads da parede.",
            "Ver exemplo. gmail da parede.",
            "Ver exemplo. ltda da parede.",
            "Ver exemplo.c0m da parede.",
            "Ver exemplo.c\u00f6m da parede.",
            "Ver exemplo.c\u03bfm da parede.",
            "Ver exemplo.c\u043em da parede.",
            "Ver exemplo.c o m da parede.",
            "Ver exemplo.x y z da parede.",
            "Ver exemplo . c o m da parede.",
            "Ver exemplo.c-o-m da parede.",
            "Ver exemplo.c_o_m da parede.",
            "Ver sub.exemplo.abc da parede.",
            "Ver exemplo.abc.com.br da parede.",
            "Ver exemplo.com.abc da parede.",
        ):
            registro = registro_consentido()
            registro["pedido"]["texto"] = texto
            self.assertTrue(validador.validar_registro(registro), texto)
        for texto in (
            "Arquivo parede.ifc da parede.",
            "Modelo parede.rvt, script.py, nota.md e dados.json.",
            "Arquivo parede.dwg e planta.dxf e foto.png e "
            "planilha.xlsx.",
            "Arquivo parede.pdf, dados.csv, nota.txt, imagem.jpg, "
            "desenho.svg, video.mp4.",
            "Modelo parede.skp, parede.blend, parede.nwd, "
            "parede.rfa, parede.step.",
            "Script script.js, script.ts, estilo.css, pagina.html, "
            "dados.xml, config.yaml, config.yml, config.toml.",
            "Arquivo pacote.tar, pacote.gz, pacote.rar, doc.docx, "
            "doc.pptx, doc.odt, doc.ods.",
            "Arquivo pacote.zip e video.mov da parede.",
            "Arquivo script.java e estilo.map da parede.",
            "Arquivo parede . ifc da parede.",
            "Arquivo nota.md.txt da parede.",
            "Versao 1.2.3 do modelo da parede.",
            "Versao v1.2 do modelo.",
            "Cap. 8 da parede.",
            "Ex. parede alta da sala.",
            "Obs. parede alta.",
            "Fig. parede alta.",
            "Etc. parede alta.",
            "Criar parede. Com cota de 3000 mm.",
            "Criar parede. Online depois da cota.",
            "Aula (online) da parede.",
            "Marcar ponto com a parede.",
            "Medida 12345.678 mm e 0,15 m da parede.",
            "Parede 3000 x 2100 mm da parede.",
            "Pedido/ação na parede.",
            "Parede/piso da sala.",
            "Ver parede-alta da sala.",
            "Codigo codigo_parede da sala.",
            "Placeholder [NOME] e [PROJETO] da parede.",
            "Tipo=externa e altura=3000 mm da parede.",
            "Parede 3000*2100 mm da sala.",
            "Item#123 da parede.",
            "Ver parede[1] da sala.",
            "Ver parede (externa) da sala.",
        ):
            registro = registro_consentido()
            registro["pedido"]["texto"] = texto
            self.assertEqual(validador.validar_registro(registro), [], texto)

    def test_revisao_825_watchdog_0605_soletrado_e_misto(self):
        # Revisao 06:05 do PR #825: sondagem sintetica reproduziu
        # TLD soletrado letra a letra com separador colado ou
        # ponto espacado (c.o.m, c .o .m, c. o. m, c/o/m, c|o|m,
        # [c][o][m]) e separador misto colado que nao e prosa
        # (.-, ._, _-, -_, .|, |., .[rotulo], .[.]) passando
        # verdes com rotulo final generico. Correcao no mesmo
        # contrato fail-closed, sem sobrebloquear abreviatura de
        # uma letra (e.g./i.e.), secao a.b.c, arquivo do fluxo,
        # versao, atribuicao nem prosa. Simbolo unico/duplo de
        # prosa, atribuicao ou codigo e pontuacao soletrada
        # (,;:=) seguem ambiguos para a revisao humana.
        for texto in (
            "Ver exemplo.c.o.m da parede.",
            "Ver exemplo.x.y.z da parede.",
            "Ver exemplo .c.o.m da parede.",
            "Ver exemplo. c.o.m da parede.",
            "Ver exemplo.c .o .m da parede.",
            "Ver exemplo.c. o. m da parede.",
            "Ver exemplo . c . o . m da parede.",
            "Ver exemplo.c/o/m da parede.",
            "Ver exemplo.c|o|m da parede.",
            "Ver exemplo.c\\o\\m da parede.",
            "Ver exemplo[c][o][m] da parede.",
            "Ver exemplo(c)(o)(m) da parede.",
            "Ver exemplo[c.o.m] da parede.",
            "Ver exemplo.[c][o][m] da parede.",
            "Ver exemplo|c|o|m da parede.",
            "Ver exemplo|c.o.m da parede.",
            "Ver exemplo~c~o~m da parede.",
            "Ver exemplo^c^o^m da parede.",
            "Ver exemplo.c~o~m da parede.",
            "Ver exemplo.c^o^m da parede.",
            "Ver exemplo.c&o&m da parede.",
            "Ver exemplo.c+o+m da parede.",
            "Ver exemplo.|c|o|m da parede.",
            "Ver exemplo.-africa da parede.",
            "Ver exemplo._africa da parede.",
            "Ver exemplo_-africa da parede.",
            "Ver exemplo-_africa da parede.",
            "Ver exemplo.|africa da parede.",
            "Ver exemplo|.africa da parede.",
            "Ver exemplo.\\africa da parede.",
            "Ver exemplo\\.africa da parede.",
            "Ver exemplo.[africa] da parede.",
            "Ver exemplo.[.]africa da parede.",
            "Ver exemplo..[africa] da parede.",
        ):
            registro = registro_consentido()
            registro["pedido"]["texto"] = texto
            self.assertTrue(validador.validar_registro(registro), texto)
        for texto in (
            "Ver e.g. parede alta da sala.",
            "Ver i.e. parede alta da sala.",
            "Secao a.b.c da parede.",
            "Nota a.b da parede.",
            "Arquivo parede.ifc e nota.md da parede.",
            "Arquivo parede.v2.ifc da parede.",
            "Versao 1.2.3 do modelo da parede.",
            "Cap. 8 da parede.",
            "Ex. parede alta da sala.",
            "Criar parede. Com cota de 3000 mm.",
            "Aula (online) da parede.",
            "Pedido/acao na parede.",
            "Ver parede-alta da sala.",
            "Codigo codigo_parede da sala.",
            "Codigo codigo__parede da sala.",
            "Tipo=externa e altura=3000 mm da parede.",
            "Marcar ponto com a parede.",
            "Placeholder [NOME] e [PROJETO] da parede.",
        ):
            registro = registro_consentido()
            registro["pedido"]["texto"] = texto
            self.assertEqual(validador.validar_registro(registro), [], texto)

    def test_revisao_825_watchdog_0635_misto_e_colchete(self):
        # Revisao 06:35 do PR #825 (revisor anterior interrompido
        # por timeout apos avancar a HEAD, sem veredito/merge,
        # reconciliado sem duplicar; sincronizacao em uniao pos-827
        # sem reversao): sondagem sintetica reproduziu separador
        # misto com ponto/simbolo dos dois lados (.-., .-_, |.|,
        # ~.~), misto colado em colchete (.-[rotulo], |.[rotulo],
        # espaco antes do ponto+colchete, ponto espacado+colchete),
        # colchete envolvendo ponto+rotulo ((.rotulo), .[.rotulo],
        # aninhado), colchete duplo apos ponto e TLD soletrado apos
        # ponto+espaco (. c o m) passando verdes com rotulo final
        # generico. Correcao no mesmo contrato fail-closed, sem
        # sobrebloquear parenteses de prosa, valor (.5), arquivo
        # entre parenteses, frase seguinte nem placeholder. Ponto+
        # espaco+colchete simples (. (rotulo), nota de rodape),
        # simbolo unico/duplo de prosa e pontuacao soletrada
        # seguem ambiguos para a revisao humana.
        for texto in (
            "Ver exemplo.-.africa da parede.",
            "Ver exemplo.-_africa da parede.",
            "Ver exemplo|.|africa da parede.",
            "Ver exemplo~.~africa da parede.",
            "Ver exemplo(.africa) da parede.",
            "Ver exemplo[.africa] da parede.",
            "Ver exemplo{.africa} da parede.",
            "Ver exemplo<.africa> da parede.",
            "Ver exemplo( .africa ) da parede.",
            "Ver exemplo.[.africa] da parede.",
            "Ver exemplo[(.africa)] da parede.",
            "Ver exemplo. ((africa)) da parede.",
            "Ver exemplo .[africa] da parede.",
            "Ver exemplo. .[africa] da parede.",
            "Ver exemplo . .[africa] da parede.",
            "Ver exemplo.-[africa] da parede.",
            "Ver exemplo|.[africa] da parede.",
            "Ver exemplo. c o m da parede.",
            "Ver exemplo. x y z da parede.",
            "Ver exemplo. c  o  m da parede.",
        ):
            registro = registro_consentido()
            registro["pedido"]["texto"] = texto
            self.assertTrue(validador.validar_registro(registro), texto)
        for texto in (
            "Aula (online) da parede.",
            "Nota [verificar] da parede.",
            "Item (1.5) da parede.",
            "Secao (a.b) da parede.",
            "Valor (.5) da parede.",
            "Arquivo (.py) e (.ifc) da parede.",
            "Criar parede. (Com cota) da sala.",
            "Criar parede. Com cota de 3000 mm.",
            "Placeholder [NOME] e [PROJETO] da parede.",
            "Ver e.g. parede alta da sala.",
            "Arquivo parede.ifc e nota.md da parede.",
            "Marcar ponto com a parede.",
        ):
            registro = registro_consentido()
            registro["pedido"]["texto"] = texto
            self.assertEqual(validador.validar_registro(registro), [], texto)

    def test_revisao_825_watchdog_0705_ponto_simbolo_e_colchete_espacado(self):
        # Revisao 07:05 do PR #825 (revisores anteriores
        # interrompidos por timeout apos avancar a HEAD, sem
        # veredito/merge, reconciliado sem duplicar; HEAD
        # despachada ja sincronizada em uniao pos-828): sondagem
        # sintetica reproduziu ponto+simbolo/simbolo+ponto colados
        # com simbolo que nao e prosa (.=, =., .+, +., .!, !., .?,
        # ?., .$, $., .%, %., .&, &.), colchete colado com espaco
        # interno ([ rotulo ], .[ rotulo ]) e simbolo nao-prosa
        # colado em colchete (|[rotulo], /[rotulo], ~[rotulo],
        # ^[rotulo]) passando verdes com rotulo final generico,
        # apesar de o contrato documentar ponto+simbolo generico.
        # Correcao no mesmo contrato fail-closed, sem sobrebloquear
        # nota com espaco antes do colchete, ponto+espaco+colchete
        # simples, atribuicao, soma, percentual, lista, secao,
        # arquivo nem placeholder. Barra, virgula, ponto e virgula
        # e dois-pontos com ponto seguem ambiguos para a revisao
        # humana.
        for texto in (
            "Ver exemplo.=africa da parede.",
            "Ver exemplo=.africa da parede.",
            "Ver exemplo.+africa da parede.",
            "Ver exemplo+.africa da parede.",
            "Ver exemplo.!africa da parede.",
            "Ver exemplo!.africa da parede.",
            "Ver exemplo.?africa da parede.",
            "Ver exemplo?.africa da parede.",
            "Ver exemplo.$africa da parede.",
            "Ver exemplo$.africa da parede.",
            "Ver exemplo.%africa da parede.",
            "Ver exemplo%.africa da parede.",
            "Ver exemplo.&africa da parede.",
            "Ver exemplo&.africa da parede.",
            "Ver exemplo[ africa ] da parede.",
            "Ver exemplo.[ africa ] da parede.",
            "Ver exemplo( africa ) da parede.",
            "Ver exemplo|[africa] da parede.",
            "Ver exemplo/[africa] da parede.",
            "Ver exemplo~[africa] da parede.",
            "Ver exemplo^[africa] da parede.",
        ):
            registro = registro_consentido()
            registro["pedido"]["texto"] = texto
            self.assertTrue(validador.validar_registro(registro), texto)
        for texto in (
            "Nota [verificar] da parede.",
            "Aula (online) da parede.",
            "Criar parede. (Com cota) da sala.",
            "Valor (.5) da parede.",
            "Arquivo (.py) e parede.ifc da sala.",
            "Item [1] e faixa [10, 20] da parede.",
            "Lista [parede, porta] da sala.",
            "Nota. [verificar] da parede.",
            "Ver etc., seguinte da parede.",
            "Valor = 10 e soma a+b da parede.",
            "Ver 100% concluido da parede.",
            "Item1, item2 e secao 1: titulo da parede.",
            "Criar parede. Com cota de 3000 mm.",
            "Placeholder [NOME] da parede.",
        ):
            registro = registro_consentido()
            registro["pedido"]["texto"] = texto
            self.assertEqual(validador.validar_registro(registro), [], texto)

    def test_revisao_825_watchdog_0750_colchete_sem_fecho(self):
        # Revisao 07:50 do PR #825 (revisor anterior interrompido
        # por timeout apos ressincronizar em uniao pos-829, sem
        # veredito/merge, reconciliado sem duplicar; HEAD
        # despachada atras 0 sobre a main): sondagem sintetica
        # reproduziu colchete de abertura colado sem fechamento,
        # colchete duplo, sufixo colado apos o fechamento e
        # ditado dentro do colchete ([dot rotulo]) passando
        # verdes com rotulo final generico, apesar de o colchete
        # colado fechado ja recusar. Correcao no mesmo contrato
        # fail-closed, sem sobrebloquear nota com espaco antes
        # do colchete, lista espacada, comparacao colada, arquivo
        # nem placeholder. Simbolo unico de prosa/atribuicao/
        # codigo com TLD palavra segue limite nomeado para a
        # revisao humana.
        for texto in (
            "Ver exemplo[africa da parede.",
            "Ver exemplo(africa da parede.",
            "Ver exemplo{africa da parede.",
            "Ver exemplo[ africa da parede.",
            "Ver exemplo( africa da parede.",
            "Ver exemplo[[africa da parede.",
            "Ver exemplo((africa da parede.",
            "Ver exemplo[.africa da parede.",
            "Ver exemplo[.[africa da parede.",
            "Ver exemplo[[africa]] da parede.",
            "Ver exemplo((africa)) da parede.",
            "Ver exemplo[[africa] da parede.",
            "Ver exemplo[africa]extra da parede.",
            "Ver exemplo(africa)extra da parede.",
            "Ver exemplo{africa}extra da parede.",
            "Ver exemplo<africa>extra da parede.",
            "Ver exemplo[africa]2 da parede.",
            "Ver exemplo[dot africa] da parede.",
            "Ver exemplo(dot africa) da parede.",
            "Ver exemplo[ponto africa] da parede.",
            "Ver exemplo[dot. africa] da parede.",
        ):
            registro = registro_consentido()
            registro["pedido"]["texto"] = texto
            self.assertTrue(validador.validar_registro(registro), texto)
        for texto in (
            "Nota [verificar] da parede.",
            "Aula (online) da parede.",
            "Item [1] e faixa [10, 20] da parede.",
            "Lista [parede, porta] da sala.",
            "Placeholder [NOME] da parede.",
            "Nota. [verificar] da parede.",
            "Valor (.5) da parede.",
            "Arquivo (.py) e parede.ifc da sala.",
            "Ver parede<porta e parede>porta da sala.",
            "Ver 1)parede da sala.",
            "Criar parede. Com cota de 3000 mm.",
            "Ver modelo[.py da sala.",
        ):
            registro = registro_consentido()
            registro["pedido"]["texto"] = texto
            self.assertEqual(validador.validar_registro(registro), [], texto)

    def test_copia_profunda_nao_muta_exemplo(self):
        registro = exemplo_sintetico()
        copia = copy.deepcopy(registro)
        copia["pedido"]["texto"] = "outro"
        self.assertNotEqual(registro["pedido"]["texto"], "outro")


if __name__ == "__main__":
    unittest.main()
