"""VTX-083: papéis administrativos preparados, ativação aguardando gatilho."""

import json
import re
import unicodedata
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
PASTA = ROOT / "knowledge/papeis/administrativos"
PAPEIS = {
    "comercial.md": "Comercial",
    "financeiro.md": "Financeiro",
    "juridico.md": "Jurídico",
    "lgpd-encarregado.md": "LGPD",
}
EVIDENCIA = (
    ROOT / "docs/evidencias/vtx-083-papeis-administrativos-2026-12-17.md"
)


def texto(caminho):
    return caminho.read_text(encoding="utf-8")

def _normalizar(conteudo):
    """Minúsculas sem acento/invisível, só para detectar (nunca ecoar)."""
    decomposto = unicodedata.normalize("NFKD", conteudo)
    sem_marca = "".join(
        c for c in decomposto if not unicodedata.combining(c)
    )
    sem_invisivel = re.sub(
        r"[\u200b-\u200f\u202a-\u202e\u2060\ufeff]", "", sem_marca
    )
    return sem_invisivel.lower()


# Enquanto a VTX-083 estiver aguardando, nenhum documento do pacote pode
# declarar ativação, execução externa, conformidade, contato/documento,
# preço/alíquota ou credencial — nem em grafia disfarçada. A ativação
# legítima muda status, mestre/diário e este contrato no mesmo pacote.
_PADROES_PROIBIDOS = {
    "ativacao_declarada": re.compile(
        r"\bpape(?:l|is)\s+(?:\w+\s+)?ativ[oa]s?\b"
        r"|\bpapeis\s+(?:ja\s+)?(?:estao|ficaram)\s+ativ"
        r"|\bativad[oa]s?\s+desde\b"
        r"|\b(?:ja\s+)?(?:esta|estao|foi|foram|ficou|ficaram)\s+ativ"
        r"|\bativacao\s+(?:concluida|feita|realizada|efetivada)\b"
        r"|\b(?:entrou|entra)\s+em\s+(?:operacao|funcionamento)\b"
        r"|\bem\s+(?:operacao|funcionamento)\s+desde\b"
        r"|\boperando\s+desde\b"
        r"|\bvigente\s+desde\b"
        r"|\besta\s+ativ[oa]\b"
        r"|\b(?:ativamos|ativou|ativaram)\b"
        r"|\bpape(?:l|is)\b[^.\n]{0,30}\bem\s+atividade\b"
        r"|\b(?:comecou|passou|comecaram|passaram)\s+a\s+operar\b"
        r"|\bem\s+vigencia\b|\bvigentes?\s+desde\b"
        r"|\bfuncao\s+(?:\w+\s+)?ativ[oa]\b"
        r"|\bhabilitad[oa]s?\s+para\s+(?:atender|operar|executar)\b"
    ),
    "execucao_sem_samuel": re.compile(
        r"\bpode(?:m)?\s+(?:assinar|cobrar|enviar|comunicar|"
        r"movimentar|emitir|negociar|publicar|contatar|fechar|"
        r"contratar|pagar)\b"
        r"|\bautorizad[oa]s?\s+(?:a\s+)?(?:assinar|cobrar|enviar|"
        r"comunicar|movimentar|emitir|negociar|publicar|contatar|"
        r"fechar|contratar|pagar)\b"
        r"|\b(?:vai|vao|ira|irao)\s+(?:assinar|cobrar|enviar|"
        r"comunicar|movimentar|emitir|negociar|publicar|contatar|"
        r"fechar|contratar|pagar)\b"
        r"|\b(?:assina\s+contratos|cobra\s+clientes|"
        r"envia\s+propostas|fecha\s+contratos)\b"
        r"|\b(?:assinara|cobrara|enviara|comunicara|movimentara|"
        r"emitira|negociara|publicara|contatara)\b"
        r"|\bsem\s+(?:o\s+)?samuel\b"
        r"|\bsem\s+(?:aprovacao|autorizacao|decisao|aval)\s+"
        r"(?:do|de)\s+samuel\b"
        r"|\b(?:dispensa|independentemente\s+do|nao\s+precisa\s+"
        r"(?:do|de))\s+(?:o\s+)?samuel\b"
        r"|\bsem\s+passar\s+pel[oa]\s+samuel\b"
        r"|\bnao\s+depende\s+d[eo]\s+samuel\b"
        r"|\bindependente\s+d[eo]\s+samuel\b"
    ),
    "conformidade_declarada": re.compile(
        r"\bem\s+conformidade\b"
        r"|(?<!nenhuma )\bconformidade\s+"
        r"(?:garantida|declarada|assegurada)\b"
        r"|\b(?:totalmente|plenamente)\s+conforme\b"
        r"|\bconforme\s+(?:a|com\s+a)\s+(?:lgpd|lei)\b"
        r"|\badequad[oa]\s+a\s+(?:lgpd|lei)\b"
        r"|\b(?:eu\s+)?sou\s+(?:o\s+)?encarregado\b"
        r"|\bencarregado\s+(?:designado|nomeado)\s*[:\-]"
        r"|\bencarregado\s*[:\-]\s*\w"
        r"|\bencarregado\s+e\s+(?!ato\b)\w"
        r"|\bdpo\s*[:\-]\s*\w"
        r"|\b(?:cumprimos|atende|atendemos)\s+a\s+(?:lgpd|lei)\b"
        r"|\b(?:encarregado|dpo)\s+(?:designado|nomeado)\s+"
        r"(?!pelo\b|formalmente\b)\w"
        r"|\bresponsavel\s+pelo\s+tratamento\s*[:\-]\s*\w"
    ),
    "contato_ou_documento": re.compile(
        r"[\w.+-]+\s*@\s*[\w-]+\s*\.\s*[\w.-]+"
        r"|\b[\w.+-]+\s*(?:\[at\]|\(at\)|arroba)\s*[\w-]+"
        r"\s*(?:\.|ponto|\[dot\]|\(dot\))\s*[\w-]+"
        r"|\(\d{2}\)\s*9?\d{4}[- ]\d{4}"
        r"|\b(?:\+55\s*)?\d{2}\s+9\d{4}[- ]\d{4}\b"
        r"|\b(?:\+55\s*)?\d{2}\s+[2-5]\d{3}[- ]\d{4}\b"
        r"|\b\d{3}[. ]\d{3}[. ]\d{3}[- ]\d{2}\b"
        r"|\b\d{2}[. ]\d{3}[. ]\d{3}[/ ]\d{4}[- ]\d{2}\b"
        r"|\b\d{11}\b|\b\d{14}\b"
        r"|https?://|\bwww\.[\w-]+\."
        r"|\b[\w-]+\.(?:com\.br|com|net|org|invalid|io|dev|br|"
        r"app|site|online|tech|ai)(?:/|\b)"
    ),
    "preco_ou_aliquota": re.compile(
        r"r\$\s*\d|\$\s*\d"
        r"|\b\d+(?:[.,]\d+)?\s*%"
        r"|\b\d+(?:[.,]\d+)?\s+por\s+cento\b"
        r"|\b\d+(?:[.,]\d+)?\s+reais\b"
        r"|\bpreco\s+fechado\b|\bpreco\s*[:=]\s*\d"
        r"|\b(?:mensalidade|valor)(?:\s+mensal)?\s*[:=]?\s*"
        r"(?:de\s+)?\d"
        r"|\b(?:custa|investimento\s+de)\s+\d"
        r"|\b(?:usd|eur|dolar(?:es)?)\s*\d"
        r"|\baliquota\s+(?:de\s+)?\d"
        r"|\baliquota\s*[:=]\s*\w"
        r"|\btaxa\s*(?:de\s+)?[:=]\s*\d|\btaxa\s+de\s+\d"
        r"|\baliquota\s+(?:de\s+)?\w+\s+por\s+cento\b"
    ),
    "credencial_atribuida": re.compile(
        r"\b(?:senha|password|api[_ \-]?key|access[_ \-]?token|"
        r"token|credencia(?:l|is)|segredo|auth|private[_ \-]?key|"
        r"chave(?:\s+privada|[_ \-]?api)?)"
        r"\s*(?:[:=]|->|=>|\be\b)\s*\S+"
        r"|\bbearer\s+[a-z0-9._\-]{4,}"
    ),
}


def violacoes_preparacao(conteudo):
    """Códigos (sem ecoar valor) do que quebra o estado de preparação."""
    normalizado = _normalizar(conteudo)
    return sorted(
        codigo
        for codigo, padrao in _PADROES_PROIBIDOS.items()
        if padrao.search(normalizado)
    )


class TestVtx083PapeisAdministrativos(unittest.TestCase):
    def test_pacote_completo_e_indice(self):
        indice = texto(PASTA / "README.md")
        for arquivo, nome in PAPEIS.items():
            self.assertTrue((PASTA / arquivo).is_file(), arquivo)
            self.assertIn(f"[{arquivo}]({arquivo})", indice)
            self.assertIn(nome, indice)
        for trecho in (
            "aguardando gatilho comercial",
            "não ativa",
            "Samuel",
            "advogado",
            "contador",
            "VTX-160",
        ):
            self.assertIn(trecho, indice)

    def test_cada_papel_tem_contrato_e_limites(self):
        for arquivo in PAPEIS:
            conteudo = texto(PASTA / arquivo)
            for secao in (
                "## Missão",
                "## Quando ativar",
                "## Entradas",
                "## Saídas (artefatos)",
                "## Fluxo",
                "## Limites",
                "## Exemplo sintético",
                "## Checklist",
            ):
                self.assertIn(secao, conteudo, f"{arquivo}: {secao}")
            self.assertIn("A2 (Samuel)", conteudo, arquivo)
            self.assertIn("A3 (nunca)", conteudo, arquivo)
            self.assertIn("sintético", conteudo, arquivo)
            self.assertIn("[A CONFIRMAR", conteudo, arquivo)

    def test_links_relativos_existem(self):
        for arquivo in ["README.md", *PAPEIS]:
            conteudo = texto(PASTA / arquivo)
            for alvo in re.findall(r"\]\(([^)]+)\)", conteudo):
                if alvo.startswith(("http://", "https://", "#")):
                    continue
                destino = (PASTA / alvo.split("#")[0]).resolve()
                self.assertTrue(destino.exists(), f"{arquivo} -> {alvo}")

    def test_sem_promessa_de_conformidade_ou_execucao(self):
        juridico = texto(PASTA / "juridico.md")
        lgpd = texto(PASTA / "lgpd-encarregado.md")
        financeiro = texto(PASTA / "financeiro.md")
        self.assertIn("não declara conformidade legal", juridico)
        self.assertIn("não se autodeclara", lgpd)
        self.assertIn("sem movimentar dinheiro", financeiro)

    def test_catalogo_roteamento_e_index(self):
        catalogo = yaml.safe_load(
            texto(ROOT / "knowledge/catalogo.yaml")
        )["documentos"]
        registros = {item["caminho"]: item for item in catalogo}
        for arquivo in ["README.md", *PAPEIS]:
            caminho = f"knowledge/papeis/administrativos/{arquivo}"
            item = registros[caminho]
            self.assertEqual(item["maturidade"], "experimental", caminho)
            self.assertEqual(
                item["proprietario"], "agente-orquestrador", caminho
            )
            self.assertIn("VTX-083", item["evidencia"], caminho)
            self.assertEqual(item["uso"]["classe"], "operacional", caminho)
            self.assertEqual(item["uso"]["carga"], "sob_demanda", caminho)
            for referencia in item["referencias"]:
                self.assertTrue((ROOT / referencia).is_file(), referencia)
        roteamento = json.loads(texto(ROOT / "knowledge/roteamento.json"))
        excluidos = {
            item["caminho"] for item in roteamento["fora_roteamento"]
        }
        for arquivo in ["README.md", *PAPEIS]:
            self.assertIn(
                f"knowledge/papeis/administrativos/{arquivo}", excluidos
            )
        indice = texto(ROOT / "knowledge/INDEX.md")
        for arquivo in ["README.md", *PAPEIS]:
            self.assertIn(f"papeis/administrativos/{arquivo}", indice)

    def test_backlog_parcial_nomeada_uma_entrada(self):
        mestre = yaml.safe_load(texto(ROOT / "backlog/projeto.yaml"))
        tarefas = {t["id"]: t for t in mestre["tarefas"]}
        self.assertEqual(tarefas["VTX-083"]["status"], "aguardando")
        self.assertEqual(
            tarefas["VTX-083"]["entregavel"],
            "knowledge/papeis/administrativos/",
        )
        diario = yaml.safe_load(texto(ROOT / "backlog/2026-12-17.yaml"))
        entradas = [t for t in diario["tarefas"] if t["id"] == "VTX-083"]
        self.assertEqual(len(entradas), 1)
        self.assertEqual(entradas[0]["status"], "aguardando")
        evidencia = texto(EVIDENCIA)
        for trecho in (
            "parcial nomeada",
            "Declaração de reuso",
            "140 registros, 129 completos, 11 pendentes",
            "Produtor não mescla",
        ):
            self.assertIn(trecho, evidencia)

    def test_conjunto_exato_sem_agente_nem_roteamento(self):
        entradas = sorted(p.name for p in PASTA.iterdir())
        self.assertEqual(entradas, sorted(["README.md", *PAPEIS]))
        for entrada in PASTA.iterdir():
            self.assertFalse(entrada.is_symlink(), entrada.name)
            self.assertTrue(entrada.is_file(), entrada.name)
        agentes = {
            p.name.lower() for p in (ROOT / "agents").iterdir()
        }
        for nome_agente in agentes:
            for proibido in (
                "comercial",
                "financeiro",
                "juridico",
                "lgpd",
                "administrativ",
            ):
                self.assertNotIn(proibido, nome_agente)
        roteamento = json.loads(texto(ROOT / "knowledge/roteamento.json"))
        roteados = {
            item["caminho"] for item in roteamento["documentos"]
        } | {item["esperado"] for item in roteamento["intencoes"]}
        for arquivo in ["README.md", *PAPEIS]:
            self.assertNotIn(
                f"knowledge/papeis/administrativos/{arquivo}", roteados
            )

    def test_documentos_sem_ativacao_nem_dado_sensivel(self):
        for arquivo in ["README.md", *PAPEIS]:
            self.assertEqual(
                violacoes_preparacao(texto(PASTA / arquivo)),
                [],
                arquivo,
            )

    def test_variantes_sinteticas_recusadas_sem_eco(self):
        # Valores montados em tempo de execução, só sintéticos.
        contato = "pessoa" + "@" + "exemplo.invalid"
        documento = ".".join(["000", "000", "000"]) + "-" + "00"
        preco = "R" + "$ 9.999"
        variantes = {
            "ativacao_declarada": "Papel ativo desde hoje.",
            "execucao_sem_samuel": (
                "Pode assinar e cobrar sem Samuel."
            ),
            "conformidade_declarada": (
                "Estamos em conformidade com a LGPD; "
                "sou o encarregado."
            ),
            "contato_ou_documento": f"Contato {contato} doc {documento}",
            "preco_ou_aliquota": f"Preço fechado: {preco}, alíquota 6%.",
            "credencial_atribuida": "senha" + "=" + "valor-sintetico",
        }
        for codigo, trecho in variantes.items():
            self.assertIn(codigo, violacoes_preparacao(trecho), codigo)
        # Grafia disfarçada: acento, invisível e largura cheia.
        disfarcado = "Papél\u200b ativo; pode\u200b cobrar."
        self.assertIn(
            "ativacao_declarada", violacoes_preparacao(disfarcado)
        )
        self.assertIn(
            "execucao_sem_samuel", violacoes_preparacao(disfarcado)
        )
        largura_cheia = "".join(
            chr(0xFF00 + ord(c) - 0x20) if c != " " else " "
            for c in "papel ativo"
        )
        self.assertIn(
            "ativacao_declarada",
            violacoes_preparacao(largura_cheia),
        )
        contato_disfarcado = "pessoa [at] exemplo ponto invalid"
        self.assertIn(
            "contato_ou_documento",
            violacoes_preparacao(contato_disfarcado),
        )
        # Variantes do mesmo mecanismo em outra grafia (revisão).
        outras = {
            "ativacao_declarada": (
                "Os papéis estão ativos; papel comercial ativo; "
                "ativação concluída; entrou em operação."
            ),
            "execucao_sem_samuel": (
                "Assinará e cobrará sem aprovação do Samuel; "
                "dispensa o Samuel."
            ),
            "conformidade_declarada": (
                "Conforme a LGPD; encarregado: pessoa sintética."
            ),
            "contato_ou_documento": (
                "Ligue 11 9" + "8765-4321 ou veja "
                + "www.exemplo.invalid"
            ),
            "preco_ou_aliquota": (
                "Mensalidade de 999 reais, 6 por cento."
            ),
            "credencial_atribuida": (
                "segredo" + "=" + "valor-sintetico"
            ),
        }
        for codigo, trecho in outras.items():
            self.assertIn(codigo, violacoes_preparacao(trecho), codigo)
        # Continuação da revisão: outras grafias do mesmo mecanismo.
        continuacao = {
            "ativacao_declarada": (
                "Ativamos os papéis; começou a operar; "
                "em vigência desde hoje."
            ),
            "execucao_sem_samuel": (
                "Pode fechar contratos; vai assinar sem passar "
                "pelo Samuel."
            ),
            "conformidade_declarada": (
                "Cumprimos a LGPD; encarregado designado "
                "pessoa sintética."
            ),
            "contato_ou_documento": (
                "Ligue 11 3456-7890; pessoa [at] exemplo "
                "[dot] invalid."
            ),
            "preco_ou_aliquota": (
                "Valor mensal: 999; alíquota de seis por cento."
            ),
            "credencial_atribuida": (
                "chave privada" + ": " + "valor-sintetico"
            ),
        }
        for codigo, trecho in continuacao.items():
            self.assertIn(codigo, violacoes_preparacao(trecho), codigo)
        # Prosa legítima de preparação não é sobrebloqueada.
        legitimo = (
            "Quando ativados, preparam minuta; nenhuma conformidade "
            "declarada, preço [A CONFIRMAR — Samuel], sem movimentar "
            "dinheiro e sem declarar conformidade legal."
        )
        self.assertEqual(violacoes_preparacao(legitimo), [])


if __name__ == "__main__":
    unittest.main()
