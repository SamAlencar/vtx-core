"""Testes do instrumento reprodutível de medição VTX-076."""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from scripts.arsenal.medir_uso import (
    agregar_frequencia_acesso,
    gerar_relatorio,
    ler_eventos,
    ler_registros_acesso,
    relatorio_frequencia_markdown,
    validar_registro_acesso,
)


class TestMedicaoArsenal(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.raiz = Path(self.tmp.name)
        subprocess.run(["git", "init", "-q", str(self.raiz)], check=True)
        subprocess.run(["git", "-C", str(self.raiz), "config", "user.email", "test@example.invalid"], check=True)
        subprocess.run(["git", "-C", str(self.raiz), "config", "user.name", "Test"], check=True)
        (self.raiz / "logs").mkdir()
        (self.raiz / "logs" / "execucoes.jsonl").write_text('{"fonte":"fixture"}\n', encoding="utf-8")
        subprocess.run(["git", "-C", str(self.raiz), "add", "logs/execucoes.jsonl"], check=True)
        subprocess.run(["git", "-C", str(self.raiz), "commit", "-qm", "fixture"], check=True)
        self.eventos = self.raiz / "eventos.jsonl"

    def tearDown(self):
        self.tmp.cleanup()

    def _gravar_eventos_versionados(self, itens):
        self.eventos.write_text("\n".join(json.dumps(x) for x in itens) + "\n", encoding="utf-8")
        subprocess.run(["git", "-C", str(self.raiz), "add", "eventos.jsonl"], check=True)
        subprocess.run(["git", "-C", str(self.raiz), "commit", "-qm", "eventos"], check=True)

    def test_conta_invocacoes_e_calcula_economia_com_fontes_versionadas(self):
        itens = [
            {"tipo": "invocacao", "rotina": "montagem_contexto", "data": "2026-12-15", "fonte": "logs/execucoes.jsonl#L1"},
            {"tipo": "comparacao_tokens", "rotina": "montagem_contexto", "data": "2026-12-15", "fonte": "logs/execucoes.jsonl#L1", "tokens_antes": 1000, "tokens_depois": 650},
        ]
        self._gravar_eventos_versionados(itens)
        eventos, invalidos = ler_eventos(self.eventos, self.raiz)
        self.assertEqual((len(eventos), invalidos), (2, 0))
        relatorio = gerar_relatorio(self.raiz, self.eventos)
        self.assertEqual(relatorio["total_invocacoes_observadas"], 1)
        self.assertEqual(relatorio["economia_tokens_absoluta"], 350)
        self.assertEqual(relatorio["economia_tokens_percentual"], 35.0)

    def test_rejeita_fonte_nao_versionada_e_comparacao_sem_base(self):
        itens = [
            {"tipo": "invocacao", "rotina": "x", "data": "2026-12-15", "fonte": "nao-existe.log"},
            {"tipo": "comparacao_tokens", "rotina": "x", "data": "2026-12-15", "fonte": "logs/execucoes.jsonl", "tokens_antes": 0, "tokens_depois": 0},
        ]
        self._gravar_eventos_versionados(itens)
        eventos, invalidos = ler_eventos(self.eventos, self.raiz)
        self.assertEqual(eventos, [])
        self.assertEqual(invalidos, 2)

    def test_amostra_sem_eventos_nao_inventa_economia(self):
        relatorio = gerar_relatorio(self.raiz, self.raiz / "ausente.jsonl")
        self.assertEqual(relatorio["total_invocacoes_observadas"], 0)
        self.assertEqual(relatorio["comparacoes_de_tokens"], 0)
        self.assertIsNone(relatorio["economia_tokens_percentual"])

    def test_rejeita_json_corrompido(self):
        self._gravar_eventos_versionados([])
        with self.eventos.open("a", encoding="utf-8") as arquivo:
            arquivo.write("{json quebrado\n")
        subprocess.run(["git", "-C", str(self.raiz), "add", "eventos.jsonl"], check=True)
        subprocess.run(["git", "-C", str(self.raiz), "commit", "-qm", "corrompido"], check=True)
        eventos, invalidos = ler_eventos(self.eventos, self.raiz)
        self.assertEqual(eventos, [])
        self.assertEqual(invalidos, 1)


def _registro(**mudancas):
    base = {
        "versao": 1,
        "id": "2026-12-16-vtx-076-produtor",
        "data": "2026-12-16",
        "tarefa": "VTX-076",
        "projeto": "vtx-core",
        "papel": "produtor",
        "origem": "declarado",
        "pr": None,
        "resultado": "pr_aberto",
        "fonte": None,
        "arquivos": [
            {
                "caminho": "knowledge/processos/fluxo-entre-agentes.md",
                "tipo": "knowledge",
                "uso": "reaproveitado",
                "utilidade": "util",
            },
            {
                "caminho": "scripts/arsenal/medir_uso.py",
                "tipo": "script",
                "uso": "consultado",
                "utilidade": "neutro",
            },
        ],
        "sucesso_fluxo": {
            "desfecho_tarefa": "parcial",
            "ci": "desconhecido",
            "retrabalho_revisao": None,
        },
        "lacunas": [
            {
                "tipo": "nao_encontrado",
                "procurado": "registro de acesso anterior",
                "descricao": "Nenhum registro declarado existia.",
            }
        ],
    }
    base.update(mudancas)
    return base


class TestFrequenciaAcessoVTX076(unittest.TestCase):
    def test_registro_valido_e_retrospectivo_exige_fonte(self):
        self.assertEqual(validar_registro_acesso(_registro()), [])
        sem_fonte = _registro(origem="retrospectivo", fonte=None)
        self.assertIn("retrospectivo_sem_fonte", validar_registro_acesso(sem_fonte))
        com_fonte = _registro(
            origem="retrospectivo",
            fonte="docs/evidencias/vtx-076/amostra-inicial.json",
        )
        self.assertEqual(validar_registro_acesso(com_fonte), [])

    def test_rejeita_segredo_caminho_absoluto_e_duplicado(self):
        segredo = _registro(
            lacunas=[
                {
                    "tipo": "incompleto",
                    "procurado": "x",
                    "descricao": "tok" + "en=" + "x" * 12,
                }
            ]
        )
        self.assertTrue(validar_registro_acesso(segredo))
        absoluto = _registro(
            arquivos=[
                {
                    "caminho": "/etc/passwd",
                    "tipo": "outro",
                    "uso": "consultado",
                    "utilidade": "nao_util",
                }
            ]
        )
        self.assertIn("caminho_invalido", validar_registro_acesso(absoluto))
        duplicado = _registro(
            arquivos=[
                {
                    "caminho": "a.md",
                    "tipo": "knowledge",
                    "uso": "consultado",
                    "utilidade": "util",
                },
                {
                    "caminho": "a.md",
                    "tipo": "knowledge",
                    "uso": "reaproveitado",
                    "utilidade": "util",
                },
            ]
        )
        self.assertIn("arquivo_duplicado", validar_registro_acesso(duplicado))

    def test_agrega_frequencia_lacunas_e_sem_registro(self):
        revisor = _registro(
            id="2026-12-16-vtx-076-revisor",
            papel="revisor",
            resultado="aprovado",
            pr=123,
            arquivos=[
                {
                    "caminho": "knowledge/processos/fluxo-entre-agentes.md",
                    "tipo": "knowledge",
                    "uso": "consultado",
                    "utilidade": "util",
                }
            ],
            sucesso_fluxo={
                "desfecho_tarefa": "fechada",
                "ci": "verde",
                "retrabalho_revisao": 1,
            },
        )
        agregado = agregar_frequencia_acesso(
            [_registro(), revisor],
            universo=[
                "knowledge/processos/fluxo-entre-agentes.md",
                "knowledge/INDEX.md",
            ],
        )
        self.assertEqual(agregado["cobertura"]["registros_validos"], 2)
        topo = agregado["frequencia_por_arquivo"][0]
        self.assertEqual(topo["registros"], 2)
        self.assertEqual((topo["reaproveitado"], topo["consultado"]), (1, 1))
        self.assertEqual(agregado["registros_por_papel"]["revisor"], 1)
        projeto = agregado["por_projeto"]["vtx-core"]
        self.assertEqual(projeto["registros"], 2)
        self.assertEqual(projeto["util"], 2)
        sucesso = agregado["sucesso_fluxo_por_projeto"]["vtx-core"]
        self.assertEqual(sucesso["desfecho_tarefa"]["fechada"], 1)
        self.assertEqual(sucesso["ci"]["verde"], 1)
        self.assertEqual(sucesso["retrabalho_revisao_ciclos"], 1)
        self.assertEqual(sucesso["retrabalho_registros_observados"], 1)
        self.assertEqual(
            agregado["lacunas_recorrentes"][0]["ocorrencias"], 2
        )
        self.assertEqual(
            agregado["universo_sem_acesso_registrado"]["arquivos"],
            ["knowledge/INDEX.md"],
        )
        markdown = relatorio_frequencia_markdown(agregado)
        self.assertIn("Viés de declaração", markdown)
        self.assertIn("fluxo-entre-agentes.md", markdown)

    def test_le_diretorio_e_exclui_id_repetido_e_invalido(self):
        with tempfile.TemporaryDirectory() as tmp:
            pasta = Path(tmp)
            linha = json.dumps(_registro())
            (pasta / "2026-12.jsonl").write_text(
                linha + "\n" + linha + "\n{quebrado\n", encoding="utf-8"
            )
            validos, invalidos = ler_registros_acesso(pasta)
        self.assertEqual((len(validos), invalidos), (1, 2))

    def test_retrospectivo_com_fonte_nao_versionada_e_excluido(self):
        self.assertIn(
            "versao_invalida", validar_registro_acesso(_registro(versao=True))
        )
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            subprocess.run(["git", "init", "-q", str(raiz)], check=True)
            registro = _registro(
                origem="retrospectivo", fonte="docs/evidencia.md"
            )
            pasta = raiz / "registro"
            pasta.mkdir()
            (pasta / "2026-12.jsonl").write_text(
                json.dumps(registro) + "\n", encoding="utf-8"
            )
            validos, invalidos = ler_registros_acesso(pasta, raiz)
            self.assertEqual((len(validos), invalidos), (0, 1))
            (raiz / "docs").mkdir()
            (raiz / "docs" / "evidencia.md").write_text("fonte\n", encoding="utf-8")
            subprocess.run(
                ["git", "-C", str(raiz), "add", "docs/evidencia.md"], check=True
            )
            validos, invalidos = ler_registros_acesso(pasta, raiz)
            self.assertEqual((len(validos), invalidos), (1, 0))

    def test_sem_registros_nao_inventa_frequencia(self):
        agregado = agregar_frequencia_acesso([], universo=["knowledge/INDEX.md"])
        self.assertEqual(agregado["cobertura"]["registros_validos"], 0)
        self.assertIsNone(agregado["taxa_reaproveitamento_geral"])
        self.assertIn(
            "nenhum registro", relatorio_frequencia_markdown(agregado)
        )


class TestEndurecimentoFailClosedVTX076(unittest.TestCase):
    """Ausência fabricada não entra: caminho, período e leitura falham fechado."""

    def test_caminho_nao_canonico_e_recusado(self):
        nao_canonicos = [
            "./knowledge/INDEX.md",
            "knowledge//INDEX.md",
            "knowledge/./INDEX.md",
            " knowledge/INDEX.md",
            "knowledge/INDEX.md ",
            "knowledge/INDEX.md#L1",
            "#",
            ".",
            "knowledge/",
            "knowledge/../segredo.md",
        ]
        for caminho in nao_canonicos:
            with self.subTest(caminho=caminho):
                registro = _registro(
                    arquivos=[
                        {
                            "caminho": caminho,
                            "tipo": "knowledge",
                            "uso": "consultado",
                            "utilidade": "util",
                        }
                    ]
                )
                self.assertIn("caminho_invalido", validar_registro_acesso(registro))
        for caminho in (".github/prompts/revisar-pr.prompt.md", ".gitleaksignore"):
            with self.subTest(caminho=caminho):
                registro = _registro(
                    arquivos=[
                        {
                            "caminho": caminho,
                            "tipo": "prompt",
                            "uso": "consultado",
                            "utilidade": "util",
                        }
                    ]
                )
                self.assertEqual(validar_registro_acesso(registro), [])

    def test_fonte_aceita_so_fragmento_de_linha(self):
        valida = _registro(
            origem="retrospectivo", fonte="docs/evidencia.md#L12"
        )
        self.assertEqual(validar_registro_acesso(valida), [])
        for fonte in ("docs/evidencia.md#L0", "docs/evidencia.md#trecho",
                      "./docs/evidencia.md"):
            with self.subTest(fonte=fonte):
                registro = _registro(origem="retrospectivo", fonte=fonte)
                self.assertIn(
                    "retrospectivo_sem_fonte", validar_registro_acesso(registro)
                )

    def test_data_de_semana_iso_e_recusada(self):
        self.assertIn(
            "data_invalida",
            validar_registro_acesso(_registro(data="2026-W51-4")),
        )

    def test_periodo_invalido_ou_invertido_falha(self):
        with self.assertRaises(ValueError):
            agregar_frequencia_acesso([_registro()], inicio="lixo")
        with self.assertRaises(ValueError):
            agregar_frequencia_acesso(
                [_registro()], inicio="2027-01-13", fim="2026-12-15"
            )
        agregado = agregar_frequencia_acesso(
            [_registro()], inicio="2026-12-15", fim="2027-01-13"
        )
        self.assertEqual(agregado["cobertura"]["registros_validos"], 1)

    def test_acessos_inexistente_falha_em_vez_de_cobertura_zero(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(FileNotFoundError):
                ler_registros_acesso(Path(tmp) / "nao-existe")
            with self.assertRaises(FileNotFoundError):
                ler_registros_acesso(Path(tmp) / "nao-existe.jsonl")

    def test_linha_corrompida_conta_invalida_sem_excecao(self):
        with tempfile.TemporaryDirectory() as tmp:
            pasta = Path(tmp)
            conteudo = (
                json.dumps(_registro()).encode("utf-8")
                + b"\n"
                + b'{"versao":1,\xff}\n'
                + b'{"id":"x","id":"y"}\n'
                + b'{"versao":NaN}\n'
            )
            (pasta / "2026-12.jsonl").write_bytes(conteudo)
            (pasta / "2027-01.jsonl").mkdir()
            validos, invalidos = ler_registros_acesso(pasta)
        self.assertEqual((len(validos), invalidos), (1, 4))

    def test_universo_duplicado_conta_uma_vez_e_absoluto_falha(self):
        agregado = agregar_frequencia_acesso(
            [],
            universo=["knowledge/INDEX.md", "knowledge/INDEX.md"],
        )
        universo = agregado["universo_sem_acesso_registrado"]
        self.assertEqual(
            (universo["universo_total"], universo["sem_registro_total"]), (1, 1)
        )
        with self.assertRaises(ValueError):
            agregar_frequencia_acesso([], universo=["/etc/passwd"])

    def test_lacuna_agrupa_espacos_e_caixa(self):
        outro = _registro(
            id="2026-12-16-vtx-076-revisor",
            lacunas=[
                {
                    "tipo": "nao_encontrado",
                    "procurado": "Registro  de   acesso anterior",
                    "descricao": "Mesma lacuna, escrita com espaços a mais.",
                }
            ],
        )
        agregado = agregar_frequencia_acesso([_registro(), outro])
        self.assertEqual(len(agregado["lacunas_recorrentes"]), 1)
        self.assertEqual(agregado["lacunas_recorrentes"][0]["ocorrencias"], 2)

    def test_coleta_versionada_continua_valida(self):
        raiz = Path(__file__).resolve().parents[1]
        validos, invalidos = ler_registros_acesso(
            raiz / "registro" / "frequencia-acesso"
        )
        self.assertEqual(invalidos, 0)
        self.assertGreater(len(validos), 0)



class TestEndurecimento2FailClosedVTX076(unittest.TestCase):
    """Segundo endurecimento: tipo malformado não derruba, futuro/teto fora."""

    def test_tipo_malformado_conta_invalido_sem_excecao(self):
        mutacoes = [
            _registro(papel=["produtor"]),
            _registro(origem=["declarado"]),
            _registro(resultado={}),
            _registro(
                arquivos=[
                    {
                        "caminho": ["knowledge/INDEX.md"],
                        "tipo": ["knowledge"],
                        "uso": "consultado",
                        "utilidade": "util",
                    }
                ]
            ),
            _registro(
                lacunas=[
                    {"tipo": ["x"], "procurado": "x", "descricao": "y"}
                ]
            ),
            _registro(
                sucesso_fluxo={
                    "desfecho_tarefa": ["parcial"],
                    "ci": ["verde"],
                    "retrabalho_revisao": None,
                }
            ),
        ]
        for registro in mutacoes:
            with self.subTest(registro=registro["id"]):
                self.assertTrue(validar_registro_acesso(registro))
        with tempfile.TemporaryDirectory() as tmp:
            pasta = Path(tmp)
            linhas = [json.dumps(_registro())] + [
                json.dumps(mutacao) for mutacao in mutacoes
            ]
            (pasta / "2026-12.jsonl").write_text(
                "\n".join(linhas) + "\n", encoding="utf-8"
            )
            validos, invalidos = ler_registros_acesso(pasta)
        self.assertEqual((len(validos), invalidos), (1, len(mutacoes)))

    def test_data_futura_e_tetos_recusados(self):
        self.assertIn(
            "data_futura", validar_registro_acesso(_registro(data="2099-01-01"))
        )
        self.assertTrue(validar_registro_acesso(_registro(pr=10**18)))
        self.assertTrue(
            validar_registro_acesso(
                _registro(
                    sucesso_fluxo={
                        "desfecho_tarefa": "parcial",
                        "ci": "verde",
                        "retrabalho_revisao": 10**18,
                    }
                )
            )
        )
        muitos = [
            {
                "caminho": f"knowledge/f{i}.md",
                "tipo": "knowledge",
                "uso": "consultado",
                "utilidade": "util",
            }
            for i in range(501)
        ]
        self.assertIn(
            "arquivos_excedentes",
            validar_registro_acesso(_registro(arquivos=muitos)),
        )

    def test_caminho_controle_invisivel_percent_e_nfd_recusado(self):
        for caminho in (
            "knowledge/a\nb.md",
            "knowledge/a\u200bb.md",
            "knowledge/a\ud800.md",
            "knowledge/%2e%2e/segredo.md",
            "knowledge/cafe\u0301.md",
            "knowledge/ arquivo.md",
            "knowledge/arquivo.md.",
        ):
            with self.subTest(caminho=repr(caminho)):
                registro = _registro(
                    arquivos=[
                        {
                            "caminho": caminho,
                            "tipo": "knowledge",
                            "uso": "consultado",
                            "utilidade": "util",
                        }
                    ]
                )
                self.assertIn(
                    "caminho_invalido", validar_registro_acesso(registro)
                )
        duplicado_caixa = _registro(
            arquivos=[
                {
                    "caminho": "Knowledge/INDEX.md",
                    "tipo": "knowledge",
                    "uso": "consultado",
                    "utilidade": "util",
                },
                {
                    "caminho": "knowledge/index.md",
                    "tipo": "knowledge",
                    "uso": "reaproveitado",
                    "utilidade": "util",
                },
            ]
        )
        self.assertIn(
            "arquivo_duplicado", validar_registro_acesso(duplicado_caixa)
        )

    def test_segredo_em_outra_grafia_recusado_sem_sobre_bloquear(self):
        for texto in (
            "senha -> valor-sintetico",
            "credenciais=valor-sintetico",
            "codigo_secreto: valor-sintetico",
            "bearer=valor-sintetico",
            "api_key=valor-sintetico",
        ):
            with self.subTest(texto=texto):
                registro = _registro(
                    lacunas=[
                        {
                            "tipo": "incompleto",
                            "procurado": texto,
                            "descricao": "lacuna sintetica",
                        }
                    ]
                )
                self.assertTrue(validar_registro_acesso(registro))
        prosa = _registro(
            lacunas=[
                {
                    "tipo": "incompleto",
                    "procurado": "token de leitura para alertas",
                    "descricao": "Credencial de leitura depende de decisao.",
                }
            ]
        )
        self.assertEqual(validar_registro_acesso(prosa), [])

    def test_diretorio_vazio_falha_e_jsonl_maiusculo_e_lido(self):
        with tempfile.TemporaryDirectory() as tmp:
            pasta = Path(tmp)
            with self.assertRaises(FileNotFoundError):
                ler_registros_acesso(pasta)
            (pasta / "2026-12.JSONL").write_text(
                json.dumps(_registro()) + "\n", encoding="utf-8"
            )
            validos, invalidos = ler_registros_acesso(pasta)
        self.assertEqual((len(validos), invalidos), (1, 0))

    def test_agregador_recusa_registro_nao_validado_e_duplicado(self):
        with self.assertRaises(ValueError):
            agregar_frequencia_acesso([{"id": "x"}])
        with self.assertRaises(ValueError):
            agregar_frequencia_acesso([_registro(), _registro()])
        with self.assertRaises(ValueError):
            agregar_frequencia_acesso([], invalidos=-1)

    def test_lacuna_agrupa_acento_e_markdown_escapa_caminho(self):
        outro = _registro(
            id="2026-12-16-vtx-076-revisor",
            lacunas=[
                {
                    "tipo": "nao_encontrado",
                    "procurado": "régistro de acesso anterior",
                    "descricao": "Mesma lacuna com acento.",
                }
            ],
            arquivos=[
                {
                    "caminho": "knowledge/a|b`c.md",
                    "tipo": "knowledge",
                    "uso": "consultado",
                    "utilidade": "util",
                }
            ],
        )
        agregado = agregar_frequencia_acesso([_registro(), outro])
        self.assertEqual(len(agregado["lacunas_recorrentes"]), 1)
        markdown = relatorio_frequencia_markdown(agregado)
        self.assertIn(r"knowledge/a\|b\`c.md", markdown)

    def test_evento_rotina_campo_extra_futuro_e_fonte_ausente(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            subprocess.run(["git", "init", "-q", str(raiz)], check=True)
            subprocess.run(
                ["git", "-C", str(raiz), "config", "user.email", "t@e.invalid"],
                check=True,
            )
            subprocess.run(
                ["git", "-C", str(raiz), "config", "user.name", "T"],
                check=True,
            )
            (raiz / "fonte.md").write_text("fonte\n", encoding="utf-8")
            itens = [
                {
                    "tipo": "invocacao",
                    "rotina": "senha -> valor-sintetico",
                    "data": "2026-12-16",
                    "fonte": "fonte.md",
                },
                {
                    "tipo": "invocacao",
                    "rotina": "montagem_contexto",
                    "data": "2099-01-01",
                    "fonte": "fonte.md",
                },
                {
                    "tipo": "invocacao",
                    "rotina": "montagem_contexto",
                    "data": "2026-12-16",
                    "fonte": "fonte.md",
                    "extra": "texto livre",
                },
                {
                    "tipo": "comparacao_tokens",
                    "rotina": "montagem_contexto",
                    "data": "2026-12-16",
                    "fonte": "fonte.md",
                    "tokens_antes": 10**18,
                    "tokens_depois": 1,
                },
            ]
            eventos = raiz / "eventos.jsonl"
            eventos.write_text(
                "\n".join(json.dumps(item) for item in itens) + "\n",
                encoding="utf-8",
            )
            subprocess.run(
                ["git", "-C", str(raiz), "add", "fonte.md", "eventos.jsonl"],
                check=True,
            )
            subprocess.run(
                ["git", "-C", str(raiz), "commit", "-qm", "fixture"],
                check=True,
            )
            validos, invalidos = ler_eventos(eventos, raiz)
            self.assertEqual((len(validos), invalidos), (0, 4))
            relatorio = gerar_relatorio(raiz, raiz / "ausente.jsonl")
            self.assertFalse(relatorio["eventos_fonte_presente"])
            self.assertTrue(
                any("ausente" in limite for limite in relatorio["limites"])
            )

    def test_revisor_variantes_mesmo_mecanismo_fechadas(self):
        # Lacuna repetida no registro inflaria a recorrência.
        duplicada = _registro(
            lacunas=[
                {"tipo": "incompleto", "procurado": "guia sintético",
                 "descricao": "a"},
                {"tipo": "incompleto", "procurado": "GUIA SINTETICO",
                 "descricao": "b"},
            ]
        )
        self.assertIn("lacuna_duplicada", validar_registro_acesso(duplicada))
        # Grafia disfarçada do mesmo segredo/contato na lacuna.
        for texto in (
            '"senha": "valor-sintetico"',
            "api key = valor-sintetico",
            "secret key: valor-sintetico",
            "chave de acesso = valor-sintetico",
            "token de acesso: valor-sintetico",
            "contato [at] exemplo [dot] com",
            "\uff53\uff45\uff4e\uff48\uff41\uff1dvalor-sintetico",
            "sénha=valor-sintetico",
        ):
            with self.subTest(texto=texto):
                registro = _registro(
                    lacunas=[{"tipo": "incompleto", "procurado": "x",
                              "descricao": texto}]
                )
                self.assertTrue(validar_registro_acesso(registro))
        # Caminho fullwidth/seletor de variação divide a frequência.
        for caminho in ("\uff4bnowledge/INDEX.md", "knowledge/INDEX.md\ufe0f"):
            registro = _registro(
                arquivos=[{"caminho": caminho, "tipo": "knowledge",
                           "uso": "consultado", "utilidade": "util"}]
            )
            self.assertIn("caminho_invalido", validar_registro_acesso(registro))
        self.assertTrue(validar_registro_acesso(_registro(id="a" * 129)))
        # Chave extra não textual não derruba nem é ecoada.
        erros = validar_registro_acesso({**_registro(), 1: "x"})
        self.assertIn("campos_desconhecidos", erros)
        # Universo duplicado por caixa/tipo malformado falha fechado.
        with self.assertRaises(ValueError):
            agregar_frequencia_acesso(
                [_registro()], universo=["Knowledge/A.md", "knowledge/a.md"]
            )
        with self.assertRaises(ValueError):
            agregar_frequencia_acesso([_registro()], universo=[["x"]])
        with tempfile.TemporaryDirectory() as tmp:
            pasta = Path(tmp)
            (pasta / "2026-12.jsonl").write_text("\n\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                ler_registros_acesso(pasta)
            (pasta / "2026-12.jsonl").write_text(
                json.dumps(_registro()) + "\n", encoding="utf-8"
            )
            sub = pasta / "sub"
            sub.mkdir()
            (sub / "2026-11.jsonl").write_text(
                json.dumps(_registro()) + "\n", encoding="utf-8"
            )
            validos, invalidos = ler_registros_acesso(pasta)
            self.assertEqual((len(validos), invalidos), (1, 1))



class TestEndurecimento3FailClosedVTX076(unittest.TestCase):
    """Terceiro endurecimento: homóglifo/curinga e grafia restante."""

    def test_caminho_homoglifo_curinga_e_reservado_recusados(self):
        for caminho in (
            "knowledge/IND\u0415X.md",
            "knowledge/\u0399NDEX.md",
            "knowledge/*.md",
            "knowledge/INDEX?.md",
            "knowledge/{INDEX,ROADMAP}.md",
            "$HOME/knowledge/INDEX.md",
            "knowledge/CON.md",
            "knowledge/aux.txt",
        ):
            with self.subTest(caminho=caminho):
                registro = _registro(
                    arquivos=[{"caminho": caminho, "tipo": "knowledge",
                               "uso": "consultado", "utilidade": "util"}]
                )
                self.assertIn(
                    "caminho_invalido", validar_registro_acesso(registro)
                )
        for caminho in (
            "knowledge/caf\u00e9.md",
            "templates/web-next/app/api/agentes/[id]/route.ts",
            "docs/relatorio (final).md",
            "docs/runbooks/rotacao-token-canal-decisoes.md",
        ):
            with self.subTest(caminho=caminho):
                registro = _registro(
                    arquivos=[{"caminho": caminho, "tipo": "knowledge",
                               "uso": "consultado", "utilidade": "util"}]
                )
                self.assertEqual(validar_registro_acesso(registro), [])

    def test_segredo_contato_restante_recusado_sem_sobre_bloquear(self):
        for texto in (
            "senha - valor-sintetico",
            "senha \u00e9 valor-sintetico",
            "password is valor-sintetico",
            "Authorization Basic valor-sintetico",
            "auth: valor-sintetico",
            "nome [arroba] dominio ponto com",
            "nome@ dominio.com",
            "www.exemplo-sintetico.com",
            "hxxps://exemplo-sintetico.com",
            "https : //exemplo-sintetico.com",
            "123 456 789 09",
            "123.456.789/09",
            "12.345.678/0001-90",
            "(11) 98765-4321",
        ):
            with self.subTest(texto=texto):
                registro = _registro(
                    lacunas=[{"tipo": "incompleto", "procurado": "x",
                              "descricao": texto}]
                )
                self.assertTrue(validar_registro_acesso(registro))
        for texto in (
            "credencial e envio de dados seguem sujeitos a decisao",
            "senha e usuario do cliente nao entram no registro",
            "token expirado sem valor",
            "versao 1.2.3 do documento",
            "arquivo de exemplo.com no repositorio",
        ):
            with self.subTest(texto=texto):
                registro = _registro(
                    lacunas=[{"tipo": "incompleto", "procurado": "x",
                              "descricao": texto}]
                )
                self.assertEqual(validar_registro_acesso(registro), [])



class TestRevisao810Watchdog2105VariantesRestantes(unittest.TestCase):
    """Revisão independente: variantes restantes do mesmo mecanismo."""

    def test_caminho_glob_metacaractere_e_reservado_recusados(self):
        for caminho in (
            "knowledge/[a-z].md",
            "knowledge/[!a].md",
            "knowledge/[^a].md",
            "knowledge/a<b>.md",
            "knowledge/a!b.md",
            "knowledge/INDEX\u0661.md",
            "knowledge/COM0.md",
            "knowledge/con .md",
        ):
            with self.subTest(caminho=caminho):
                registro = _registro(
                    arquivos=[{"caminho": caminho, "tipo": "knowledge",
                               "uso": "consultado", "utilidade": "util"}]
                )
                self.assertIn(
                    "caminho_invalido", validar_registro_acesso(registro)
                )
        for caminho in (
            "templates/web-next/app/[...slug]/page.tsx",
            "knowledge/com10.md",
            "knowledge/.con",
        ):
            with self.subTest(caminho=caminho):
                registro = _registro(
                    arquivos=[{"caminho": caminho, "tipo": "knowledge",
                               "uso": "consultado", "utilidade": "util"}]
                )
                self.assertEqual(validar_registro_acesso(registro), [])

    def test_atribuicao_contato_restante_recusado_sem_sobre_bloquear(self):
        for texto in (
            "senha | valor-sintetico",
            "senha (valor-sintetico)",
            "senha [valor-sintetico]",
            "senha \u00e9 'abcdefgh'",
            "password is 'abcdefgh'",
            "pwd: valor-sintetico",
            "pass: valor-sintetico",
            "pin: 123456",
            "otp: 123456",
            "chave: valor-sintetico",
            "codigo: valor-sintetico",
            "Authorization = Basic valor-sintetico",
            "auth basic valor-sintetico",
            "https:/exemplo-sintetico.com",
            "//exemplo-sintetico.com/x",
            "www . exemplo-sintetico.com",
            "nome {arroba} dominio {ponto} com",
            "123-456-789-09",
            "12 345 678 0001 90",
            "11 98765-4321",
            "11 8765-4321",
        ):
            with self.subTest(texto=texto):
                registro = _registro(
                    lacunas=[{"tipo": "incompleto", "procurado": "x",
                              "descricao": texto}]
                )
                self.assertTrue(validar_registro_acesso(registro))
        for texto in (
            "senha / usuario nao entram no registro",
            "senha (do cliente) nao entra no registro",
            "chave do repositorio nao entra no registro",
            "codigo da tarefa VTX-076",
            "pin do cartao nao entra no registro",
            "data 2026-12-18 da rodada",
            "senha \u00e9 obrigatoria no fluxo",
        ):
            with self.subTest(texto=texto):
                registro = _registro(
                    lacunas=[{"tipo": "incompleto", "procurado": "x",
                              "descricao": texto}]
                )
                self.assertEqual(validar_registro_acesso(registro), [])



class TestRevisao810Watchdog2135VariantesRestantes(unittest.TestCase):
    """Redespacho da revisão: diário fundido e variantes restantes."""

    def test_caminho_extglob_e_barra_unicode_recusados(self):
        for caminho in (
            "knowledge/@(INDEX|ROADMAP).md",
            "knowledge/\u2215INDEX.md",
            "knowledge\u2044INDEX.md",
        ):
            with self.subTest(caminho=caminho):
                registro = _registro(
                    arquivos=[{"caminho": caminho, "tipo": "knowledge",
                               "uso": "consultado", "utilidade": "util"}]
                )
                self.assertIn(
                    "caminho_invalido", validar_registro_acesso(registro)
                )
        for caminho in (
            "templates/web-next/app/api/agentes/[id]/route.ts",
            "knowledge/caf\u00e9.md",
            "docs/relatorio (final).md",
            "knowledge/com10.md",
        ):
            with self.subTest(caminho=caminho):
                registro = _registro(
                    arquivos=[{"caminho": caminho, "tipo": "knowledge",
                               "uso": "consultado", "utilidade": "util"}]
                )
                self.assertEqual(validar_registro_acesso(registro), [])

    def test_rotulo_composto_contato_restante_sem_sobre_bloquear(self):
        for texto in (
            "client_" + "secret: valor-sintetico1",
            "user_" + "password: valor-sintetico1",
            "auth_" + "token: valor-sintetico1",
            "session_" + "cookie: valor-sintetico1",
            "senhas" + ": valor-sintetico1",
            "tokens" + ": valor-sintetico1",
            "cookies" + ": valor-sintetico1",
            "senha123" + ": valor-sintetico1",
            "senha 'valor-sintetico1'",
            "senha> valor-sintetico1",
            "basic valor-sintetico1",
            "nome at dominio dot com",
            "https:\\\\dominio-sintetico.exemplo",
            "senha do usuario" + ": valor-sintetico1",
            "senha_usuario" + ": valor-sintetico1",
        ):
            with self.subTest(texto=texto):
                registro = _registro(
                    lacunas=[{"tipo": "incompleto", "procurado": "x",
                              "descricao": texto}]
                )
                self.assertTrue(validar_registro_acesso(registro))
        for texto in (
            "prosa sobre client secret e user password sem valor",
            "tokens de acesso da tarefa",
            "cookies do navegador em prosa",
            "basicamente prosa legitima",
            "nome atencioso dotado de prosa",
            "tokenizacao: processo do fluxo",
            "senha e usuario do cliente nao entram no registro",
            "data 2026-12-18 da rodada",
        ):
            with self.subTest(texto=texto):
                registro = _registro(
                    lacunas=[{"tipo": "incompleto", "procurado": "x",
                              "descricao": texto}]
                )
                self.assertEqual(validar_registro_acesso(registro), [])


if __name__ == "__main__":
    unittest.main()


class TestConsistenciaSemanticaVTX076(unittest.TestCase):
    """Resultado sem objeto, mês trocado e fonte fantasma não contam."""

    def test_resultado_exige_pr_e_concluido_sem_pr_nao_cita_pr(self):
        for resultado in ("aprovado", "mesclado", "correcao_solicitada"):
            for pr in (None, 0, -1, True, "123"):
                erros = validar_registro_acesso(
                    _registro(resultado=resultado, pr=pr)
                )
                self.assertIn("resultado_exige_pr", erros, (resultado, pr))
            self.assertEqual(
                validar_registro_acesso(_registro(resultado=resultado, pr=123)),
                [],
            )
        self.assertIn(
            "concluido_sem_pr_com_pr",
            validar_registro_acesso(
                _registro(resultado="concluido_sem_pr", pr=123)
            ),
        )
        # Controles legítimos da coleta vigente não sobrebloqueiam:
        # produtor declara pr_aberto antes de o número existir.
        for resultado, pr in (
            ("pr_aberto", None),
            ("pr_aberto", 123),
            ("em_andamento", None),
            ("bloqueado", None),
            ("concluido_sem_pr", None),
        ):
            self.assertEqual(
                validar_registro_acesso(_registro(resultado=resultado, pr=pr)),
                [],
                (resultado, pr),
            )

    def test_data_fora_do_mes_do_arquivo_mensal_conta_invalida(self):
        with tempfile.TemporaryDirectory() as tmp:
            pasta = Path(tmp)
            fora = _registro(
                id="2026-11-30-vtx-076-produtor", data="2026-11-30"
            )
            (pasta / "2026-12.jsonl").write_text(
                json.dumps(fora) + "\n" + json.dumps(_registro()) + "\n",
                encoding="utf-8",
            )
            validos, invalidos = ler_registros_acesso(pasta)
            self.assertEqual((len(validos), invalidos), (1, 1))
            # Arquivo único mensal segue a mesma regra.
            validos, invalidos = ler_registros_acesso(pasta / "2026-12.jsonl")
            self.assertEqual((len(validos), invalidos), (1, 1))

    def test_fonte_citada_precisa_existir_versionada(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            subprocess.run(["git", "init", "-q", str(raiz)], check=True)
            pasta = raiz / "registro"
            pasta.mkdir()
            fantasma = _registro(fonte="docs/nao-existe-sintetico.md")
            (pasta / "2026-12.jsonl").write_text(
                json.dumps(fantasma) + "\n", encoding="utf-8"
            )
            validos, invalidos = ler_registros_acesso(pasta, raiz)
            self.assertEqual((len(validos), invalidos), (0, 1))
            (raiz / "docs").mkdir()
            (raiz / "docs" / "evidencia.md").write_text("fonte\n", encoding="utf-8")
            subprocess.run(
                ["git", "add", "docs/evidencia.md"], cwd=raiz, check=True
            )
            real = _registro(fonte="docs/evidencia.md")
            (pasta / "2026-12.jsonl").write_text(
                json.dumps(real) + "\n", encoding="utf-8"
            )
            validos, invalidos = ler_registros_acesso(pasta, raiz)
            self.assertEqual((len(validos), invalidos), (1, 0))


class TestRevisaoVTX076PR846(unittest.TestCase):
    """Revisor: renomear o arquivo ou citar linha inexistente não prova."""

    def test_nome_fora_do_contrato_mensal_conta_invalido(self):
        with tempfile.TemporaryDirectory() as tmp:
            pasta = Path(tmp)
            for nome in ("copia.jsonl", "2026-12-copia.jsonl", "2026-13.jsonl"):
                (pasta / nome).write_text(
                    json.dumps(_registro()) + "\n", encoding="utf-8"
                )
                validos, invalidos = ler_registros_acesso(pasta / nome)
                self.assertEqual((len(validos), invalidos), (0, 1), nome)
            # Controle: nome mensal válido com data do mês segue aceito.
            (pasta / "2026-12.jsonl").write_text(
                json.dumps(_registro()) + "\n", encoding="utf-8"
            )
            validos, invalidos = ler_registros_acesso(pasta / "2026-12.jsonl")
            self.assertEqual((len(validos), invalidos), (1, 0))

    def test_fonte_autorreferente_e_linha_inexistente(self):
        # Nada dentro do diretório do registro prova a execução: a
        # coleta, o esquema, o README e a fixture sintética são o
        # próprio instrumento, inclusive o espelho do template.
        for fonte in (
            "registro/frequencia-acesso/2026-12.jsonl",
            "registro/frequencia-acesso/esquema.json",
            "registro/frequencia-acesso/README.md",
            "registro/frequencia-acesso/fixture-sintetica.exemplo.json",
            "templates/projeto/registro/frequencia-acesso/esquema.json",
            "templates/projeto/registro/frequencia-acesso/README.md",
        ):
            self.assertIn(
                "fonte_autorreferente",
                validar_registro_acesso(_registro(fonte=fonte)),
                fonte,
            )
        # Controle: evidência fora do diretório do registro segue válida.
        self.assertEqual(
            validar_registro_acesso(
                _registro(fonte="docs/evidencias/exemplo-sintetico.md")
            ),
            [],
        )
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            subprocess.run(["git", "init", "-q", str(raiz)], check=True)
            (raiz / "docs").mkdir()
            (raiz / "docs" / "evidencia.md").write_text(
                "uma\nduas\n", encoding="utf-8"
            )
            subprocess.run(
                ["git", "add", "docs/evidencia.md"], cwd=raiz, check=True
            )
            pasta = raiz / "registro"
            pasta.mkdir()
            for fonte, esperado in (
                ("docs/evidencia.md#L2", (1, 0)),
                ("docs/evidencia.md#L3", (0, 1)),
                ("docs/evidencia.md#L999999", (0, 1)),
            ):
                (pasta / "2026-12.jsonl").write_text(
                    json.dumps(_registro(fonte=fonte)) + "\n",
                    encoding="utf-8",
                )
                validos, invalidos = ler_registros_acesso(pasta, raiz)
                self.assertEqual(
                    (len(validos), invalidos), esperado, fonte
                )
