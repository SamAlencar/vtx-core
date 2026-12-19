import re
import unicodedata
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
EVIDENCIA = RAIZ / "docs/evidencias/vtx-160-minutas-juridicas-2026-12-17.md"
JURIDICO = RAIZ / "projects/plataforma-projetos/docs/juridico"


_HOMOGLIFOS = str.maketrans({
    "\u0430": "a", "\u0435": "e", "\u043e": "o", "\u0440": "p",
    "\u0441": "c", "\u0445": "x", "\u0456": "i", "\u0458": "j",
})
_LEET = str.maketrans({"0": "o", "1": "i", "3": "e", "4": "a", "5": "s", "7": "t", "@": "a"})
_PADROES_ATIVACAO = tuple(re.compile(padrao) for padrao in (
    r"\bpublicad[oa]s?\b|\bpublicamos\b|\bpublished\b|\bis live\b|\bno ar\b",
    r"\bvigentes?\b|\bem vigor\b|\bvigencia (iniciada|comecou)\b|\beffective\b",
    r"\b(samuel|advogado)\b[^.;|]{0,40}\baprovou\b"
    r"|\baprovad[oa]s? (ja )?(pelo|por|pela) (samuel|advogado)\b"
    r"|\baprovacao (do|de) samuel (obtida|concedida|registrada)\b",
    r"\brevisao (por|do|de) advogado (ja )?(concluida|feita|realizada)\b"
    r"|\badvogado (revisou|validou)\b|\bparecer juridico (emitido|favoravel)\b",
    r"\b(dpo|encarregado)\b[^.;|]{0,30}\b(nomead|designad|definid|escolhid|appointed)"
    r"|\b(dpo|encarregado)\s*:\s*[a-z]"
    r"|\bcanal\b[^.;|]{0,30}\b(ativo|operacional)\b",
    r"\b(fornecedor|provedor|operador|suboperador\w*|hospedagem)\b[^.;|]{0,40}"
    r"\b(confirmad|selecionad|contratad|definid|escolhid|fechad)"
    r"|\bconexoes ativas\b|\bhospedad[oa] em producao\b|\bem producao\b",
    r"\bcoleta\b[^.;|]{0,40}\b(iniciada|comecou|ativa)\b"
    r"|\bdados (reais|de clientes)\b[^.;|]{0,40}\b(coletad|enviad|tratad|armazenad)"
    r"|\bdados pessoais\b[^.;|]{0,40}\b(coletados|enviados)\b"
    r"|\bdados ja (coletados|enviados|armazenados)\b"
    r"|\btratamento (iniciado|em curso)\b",
    r"\bconformidade\b[^.;|]{0,30}\bdeclarada\b|\bdeclara conformidade\b"
    r"|\bem conformidade com a lgpd\b|\bconforme a lgpd\b",
    r"\bbases? lega\w+\b[^.;|]{0,40}\bdefinid|\bretencao\b[^.;|]{0,40}\bdefinid"
    r"|\bprazo de retencao de\b",
    r"\btransferencia internacional\b[^.;|]{0,40}\b(autorizada|realizada|ativa)\b",
    r"\bcontrato (ja )?assinado\b|\btermos (ja )?aceitos\b|\baceite eletronico (ja )?ativo\b"
    r"|\bassinaturas ativas\b",
    r"\bpiloto\b[^.;|]{0,40}\b(em operacao|com usuarios reais|ativo)\b"
    r"|\bclientes (usando|ativos)\b"
    r"|\busuarios reais\b[^.;|]{0,30}\b(usando|ativos|cadastrados)\b",
    r"\bvtx[ -]?083 ativada\b|\bpapel juridico ativo\b|\bjuridico ativado\b",
    r"\bconsentimento\b[^.;|]{0,40}\b(obtido|coletado)\b|\btitulares consentiram\b",
    r"\bcobranca (ja )?(ativ\w*|iniciada)\b|\bprecos\b[^.;|]{0,20}\b(ativos|vigentes|definidos)\b",
    r"\banpd comunicada\b|\bcomunicacao a anpd (feita|realizada|enviada)\b",
    r"\bdisponivel para clientes\b",
    r"\bvalendo para\b|\bja (esta|estao) valendo\b|\bestao valendo\b|\baplicavel a partir\b|\bvigencia a partir\b"
    r"|\btermos em uso\b|\bdeu o aval\b|\baval juridico recebido\b",
    r"\bencarregad[oa]\b[^.;|]{0,30}\b(nomead|designad|definid)"
    r"|\bcontato do (dpo|encarregado)\b[^.;|]{0,30}\b(disponivel|publicado)\b"
    r"|\bjuridico em atividade\b",
    r"\b(coletamos|coletando|tratando) dados\b"
    r"|\b(dados|arquivos)\b[^.;|]{0,30}\b(guardados|retidos|mantidos) por\b"
    r"|\bbases? lega\w+\b[^.;|]{0,40}\b(escolhida|adotada)\b",
    r"\b(clientes|usuarios|titulares)\b[^.;|]{0,30}\b(assinaram|cadastrados)\b"
    r"|\bmensalidade (ativa|vigente)\b",
    r"\bja valem?\b|\bpassou a valer\b|\bpassaram a valer\b"
    r"|\bcomecou a valer\b|\bvalendo desde\b|\bin force\b|\bnow live\b"
    r"|\bgo[ -]?live\b",
    r"\buso\b[^.;|]{0,20}\b(autorizado|liberado)\b"
    r"|\b(autorizado|liberado) o uso\b|\bliberad[oa]s? para uso\b"
    r"|\bautorizad[oa]s? para uso\b|\baprovad[oa] a (publicacao|adocao)\b"
    r"|\bpublicacao aprovada\b|\bapproved by (samuel|lawyer)\b",
    r"\b(encarregad[oa]|dpo)\b[^.;|]{0,30}\bindicad"
    r"|\bcanal\b[^.;|]{0,30}\b(aberto|disponivel)\b",
    r"\b(tratamos|compartilhamos|transferimos|armazenamos)\b"
    r"|\bdados\b[^.;|]{0,30}\bcompartilhados\b"
    r"|\bdata collection (started|active)\b",
    r"\bconformidade\b[^.;|]{0,30}\b(alcancada|atingida)\b"
    r"|\b(aderente|adequado) a lgpd\b",
    r"\bbases? lega\w+\s*:\s*[a-z]|\bretencao\s*:\s*[a-z0-9]",
    r"\b(termos|contratos?|documentos?) (ja )?assinados?\b"
    r"|\bclientes (ja )?pagando\b|\bcobranca (ja )?em curso\b"
    r"|\bassinatura (ja )?cobrada\b|\bpagantes (ja )?ativos\b",
    r"\baplicavel (aos|para|desde)\b",
    r"\bpublicacao\b[^.;|]{0,40}\b(autorizad|liberad|permitid|aprovad)",
    r"\b(minutas|termos|politica|politicas)\b[^.;|]{0,40}\b(adotad[oa]s?|em uso|liberad[oa]s?)",
    r"\b(aprovad|validad|revisad)[oa]s? (ja )?(pelo|por|pela) (advogado|samuel)\b"
    r"|\b(samuel|advogado)\b[^.;|]{0,40}\b(liberou|autorizou)\b"
    r"|\bdeu sinal verde\b|\bsinal verde do samuel\b",
    r"\b(encarregad[oa]|dpo)\b[^.;|]{0,30}\b(empossad|assumiu)\b"
    r"|\bcanal\b[^.;|]{0,30}\b(recebendo|funcionando)\b",
    r"\bconformidade\b[^.;|]{0,30}\batestada\b|\blgpd cumprida\b"
    r"|\b(bases? lega\w+|retencao)\b[^.;|]{0,40}\b(fixad|estabelecid|determinad)",
    r"\btransferencia internacional\b[^.;|]{0,40}\b(em andamento|em curso|iniciada)\b"
    r"|\b(contratos?|termos) (ja )?firmados?\b"
    r"|\bpiloto\b[^.;|]{0,40}\b(rodando|funcionando|operando)\b",
    r"\bconsentimento\b[^.;|]{0,40}\b(colhido|registrado)\b"
    r"|\bcobranca (ja )?(comecou|em andamento)\b|\banpd notificada\b"
    r"|\bdisponivel (ao|para o) publico\b|\bdisponivel publicamente\b",
    r"\b(termos|politica) (ja )?(regem|rege)\b"
    r"|\bvtx[ -]?083\b[^.;|]{0,30}\b(em operacao|operando|funcionando)\b"
    r"|\bpapel juridico em exercicio\b",
    r"\blawyer approved\b|\bbeing collected\b|\bterms are binding\b"
    r"|\bbinding on (all )?users\b",
    r"\b(passou|passaram|comecou|entrou|entraram) a vigorar\b"
    r"|\bvigora(m)? (desde|a partir)\b|\b(esta|estao|segue|seguem) valendo\b"
    r"|\bdivulgad[oa]s?\b|\bdivulgamos\b|\bdeu o ok\b"
    r"|\baval\b[^.;|]{0,30}\brecebid[oa]\b"
    r"|\bparecer favoravel\b[^.;|]{0,30}\badvogado\b",
    r"\b(encarregad[oa]|dpo)\b[^.;|]{0,30}\bem exercicio\b"
    r"|\bnomeacao do (encarregado|dpo)\b[^.;|]{0,30}\b(feita|concluida|realizada)\b"
    r"|\bcontratamos\b[^.;|]{0,40}\b(fornecedor|provedor|operador|hospedagem)\b",
    r"\b(coleta|tratamento)\b[^.;|]{0,40}\bem andamento\b"
    r"|\bem conformidade\b|\bdados\b[^.;|]{0,30}\btransferid[oa]s?\b"
    r"|\bassinatura\b[^.;|]{0,30}\bconcluid[oa]\b"
    r"|\bpiloto\b[^.;|]{0,40}\bclientes reais\b",
    r"\bconsentimento\b[^.;|]{0,30}\bdado\b"
    r"|\bderam consentimento\b|\bacessivel (ao|para o) publico\b"
    r"|\blegally binding\b|\bbeing processed\b",
))


def _normalizar(texto: str) -> str:
    texto = texto.translate(_HOMOGLIFOS).lower()
    texto = unicodedata.normalize("NFKD", texto)
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    texto = texto.replace("\u00ad", "").replace("\u200b", "").replace("\ufeff", "")
    texto = re.sub(r"[*_`>#]", " ", texto)
    tokens = []
    for bruto in texto.split():
        normalizado = bruto.translate(_LEET) if any(c.isalpha() for c in bruto) else bruto
        tokens.append(normalizado)
    texto = " ".join(tokens)
    # Letra com ponto ("p.u.b.l.i.c.a.d.o") volta a ser palavra.
    texto = re.sub(
        r"\b(?:[a-z]\.){2,}[a-z]\b",
        lambda m: m.group(0).replace(".", ""),
        texto,
    )
    # Letra espaçada ("v i g e n t e") volta a ser palavra.
    texto = re.sub(
        r"\b(?:[a-z] ){2,}[a-z]\b",
        lambda m: m.group(0).replace(" ", ""),
        texto,
    )
    return texto


def afirmacoes_contraditorias(texto: str) -> list[str]:
    """Afirmações de ativação incompatíveis com minuta não vigente.

    Checklist desmarcado e negação/pendência da mesma ação são aceitos;
    afirmações positivas continuam bloqueadas mesmo com pendências alheias.
    """
    achadas = []
    linhas = []
    for linha in texto.splitlines():
        if re.match(r"\s*- \[ \]", linha):
            continue
        linhas.append(re.sub(r"^\s*- \[x\]\s*", "", linha, flags=re.IGNORECASE))
    texto_junto = " ".join(linhas)
    texto_junto = re.sub(
        r"\b(?:[A-Za-z]\.){2,}[A-Za-z]\b",
        lambda m: m.group(0).replace(".", ""),
        texto_junto,
    )
    for clausula in re.split(r"[.;|]|\bmas\b|\bporem\b|\bcontudo\b", texto_junto):
        variantes = (
            _normalizar(clausula.replace("-", " ")),
            _normalizar(clausula.replace("-", "")),
        )
        for variante in variantes:
            # Controle negativo explícito do próprio portão: a cláusula
            # proíbe afirmações; seus termos positivos são exemplos do que
            # o contrato deve recusar, não estado declarado do pacote.
            if re.search(r"\bnenhuma (?:clausula|saida) pode afirmar\b", variante):
                continue
            limpa = re.sub(r"\bnao (apenas|so|somente)\b", " ", variante)
            for padrao in _PADROES_ATIVACAO:
                for achado in padrao.finditer(limpa):
                    antes = limpa[max(0, achado.start() - 180):achado.start()]
                    dentro = limpa[achado.start():achado.end()]
                    depois = limpa[achado.end():achado.end() + 120]
                    negacao_direta = re.search(
                        r"\b(?:nao|nunca|sem|nem)\s+"
                        r"(?:(?:esta|estao|estamos|foi|foram|e|sao|sera|serao|"
                        r"ficou|ficaram|estar|estarem|seja|sejam)\s+)?"
                        r"(?:em\s+)?$",
                        antes,
                    )
                    # Negação coordenada: "não é parecer jurídico, contrato
                    # assinado, aviso vigente...". Mantida dentro da mesma
                    # cláusula; ponto-e-vírgula/ponto encerram o escopo.
                    negacao_lista = re.search(
                        r"\bnao\s+(?:e|constitui|representa|declara|ha|significa|"
                        r"se presume|se presumem)\b"
                        r"[^;|:]{0,180}$",
                        antes,
                    )
                    negacao_documental = re.search(
                        r"\bnenhuma (?:clausula|saida)\b[^,;|:]{0,500}$",
                        antes,
                    )
                    # Marcador prospectivo/pendente deve alcançar a ação
                    # na mesma cláusula; vírgulas não encerram o vínculo,
                    # mas o marcador não pode atravessar ponto/; ou |.
                    pendencia_da_acao = re.search(
                        r"\b(?:nenhum|nenhuma|devera|deverao|deve|devem|"
                        r"precisa|precisam|necessita|necessitam|"
                        r"a confirmar|"
                        r"antes de|depende|dependem|sera|serao|ira|irao|"
                        r"presumir|presuma|presumam|presume|presumem|devera observar|deve observar)\b"
                        r"[^,;|:]{0,100}$",
                        antes,
                    )
                    if pendencia_da_acao and re.search(
                        r"\b(?:ja\s+)?(?:esta|estao|foi|foram)\b",
                        antes[pendencia_da_acao.start():],
                    ):
                        # Marcador futuro/pendente de outra ação não
                        # suprime estado presente/passado já afirmado.
                        pendencia_da_acao = None
                    negacao_no_predicado = re.search(
                        r"\b(?:nao|nem|sem)\b[^,;|]{0,80}\b(?:nomead\w*|designad\w*|"
                        r"definid\w*|selecionad\w*|confirmad\w*|autorizad\w*|"
                        r"publicad\w*|vigent\w*|aprovad\w*|contratad\w*|"
                        r"indicad\w*|ativ\w*|adotad\w*|aceit\w*|cobrad\w*|escolhid\w*|coletad\w*|enviad\w*|armazenad\w*|"
                        r"operacional\w*|disponivel\w*|valendo|empossad\w*|firmad\w*|atestad\w*|fixad\w*|colhid\w*|notificad\w*|recebendo|funcionando|rodando|operando|comecou|validad\w*|liberad\w*|divulgad\w*|vigora\w*|andamento|conformidade|transferid\w*|concluid\w*|dado|acessivel|recebid\w*|clientes|reais)\b",
                        dentro,
                    )
                    negacao_pos_predicado = re.search(
                        r"\bnao\s+(?:(?:esta|estao|foi|foram|e|sao|sera|"
                        r"serao|ficou|ficaram)\s+)?"
                        r"(?:nomead\w*|designad\w*|definid\w*|selecionad\w*|"
                        r"confirmad\w*|autorizad\w*|publicad\w*|vigent\w*|"
                        r"aprovad\w*|contratad\w*|indicad\w*|ativ\w*|adotad\w*|aceit\w*|cobrad\w*|escolhid\w*|coletad\w*|enviad\w*|armazenad\w*|"
                        r"operacional\w*|disponivel\w*|valendo|empossad\w*|firmad\w*|atestad\w*|fixad\w*|colhid\w*|notificad\w*|recebendo|funcionando|rodando|operando|comecou|validad\w*|liberad\w*|divulgad\w*|vigora\w*|andamento|conformidade|transferid\w*|concluid\w*|dado|acessivel|recebid\w*)\b",
                        depois,
                    )
                    vigencia_legal = bool(
                        re.search(r"\bprazos? legais?\b[^;|]{0,30}$", antes)
                        and re.search(r"\bvigentes?\b", dentro)
                    )
                    if (
                        negacao_direta
                        or negacao_lista
                        or negacao_documental
                        or pendencia_da_acao
                        or negacao_no_predicado
                        or negacao_pos_predicado
                        or vigencia_legal
                    ):
                        continue
                    achadas.append(clausula.strip())
                    break
                else:
                    continue
                break
            else:
                continue
            break
    return achadas


@unittest.skipUnless(
    (JURIDICO / "README.md").is_file(),
    "minutas migradas em 2026-12-19 (VTX-187) para o repositório privado "
    "SamAlencar/plataforma-projetos; conteúdo conferido lá e no manifesto",
)
class TestVTX160DocumentosJuridicos(unittest.TestCase):
    def ler(self, nome: str) -> str:
        return (JURIDICO / nome).read_text(encoding="utf-8")

    def test_pacote_explicitamente_nao_publicavel(self):
        for nome in ("README.md", "termos-de-uso.md", "politica-de-privacidade.md", "mapa-de-dados.md"):
            with self.subTest(nome=nome):
                texto = self.ler(nome).lower()
                self.assertTrue(
                    any(marca in texto for marca in ("não publicad", "não publicar", "não publicável", "não vigente")),
                    msg=f"{nome} precisa indicar que não é publicação vigente",
                )

    def test_ia_com_nome_e_limite_de_responsabilidade(self):
        termos = self.ler("termos-de-uso.md")
        privacidade = self.ler("politica-de-privacidade.md")
        self.assertIn("Assistente de Modelagem e Extração de Dados", termos)
        self.assertIn("projetista", termos.lower())
        self.assertIn("Assistente de Modelagem e Extração de Dados", privacidade)
        self.assertIn("[A CONFIRMAR]", termos)
        self.assertIn("[A CONFIRMAR]", privacidade)

    def test_mapa_distingue_previsto_de_confirmado(self):
        mapa = self.ler("mapa-de-dados.md")
        self.assertIn("INVENTÁRIO DE DESENHO", mapa)
        self.assertIn("não confirmação", mapa.lower())
        self.assertIn("Base legal", mapa)
        self.assertIn("Retenção", mapa)
        self.assertIn("transferências", mapa.lower())
        self.assertIn("[A CONFIRMAR]", mapa)

    def test_arquivos_de_projeto_sao_tratados_como_dados_pessoais(self):
        for nome in ("README.md", "politica-de-privacidade.md", "mapa-de-dados.md"):
            with self.subTest(nome=nome):
                self.assertIn("dados pessoais", self.ler(nome).lower())

    def test_nao_inventa_fornecedor_ou_dpo(self):
        privacidade = self.ler("politica-de-privacidade.md")
        mapa = self.ler("mapa-de-dados.md")
        self.assertIn("DPO", privacidade)
        self.assertIn("não nomeado", privacidade)
        self.assertIn("conexoes.yaml", mapa)
        self.assertIn("conexoes: []", mapa)
        self.assertIn("Não selecionado/confirmado", mapa)

    def test_gate_de_revisao_e_aprovacao(self):
        for nome in ("README.md", "termos-de-uso.md", "politica-de-privacidade.md"):
            with self.subTest(nome=nome):
                texto = self.ler(nome).lower()
                self.assertIn("advogado", texto)
                self.assertIn("samuel", texto)
        readme = self.ler("README.md")
        self.assertIn("VTX-031", readme)
        self.assertIn("VTX-083", readme)

    def test_dependencias_sem_estado_defasado(self):
        pacote = "\n".join(
            self.ler(nome)
            for nome in ("README.md", "termos-de-uso.md", "politica-de-privacidade.md", "mapa-de-dados.md")
        )
        evidencia = EVIDENCIA.read_text(encoding="utf-8")
        for texto in (pacote, evidencia):
            self.assertNotIn("VTX-031 (LGPD e compliance) está a fazer", texto)
            self.assertNotIn("backlog mestre ainda a fazer", texto)
            self.assertIn("PR #650", texto)
        self.assertIn("VTX-031 concluída com evidência", pacote)
        self.assertIn("preparação entregue", pacote)
        self.assertIn("gatilho comercial", pacote)

    def test_pre_revisao_cobre_checklist_vtx031_com_donos(self):
        readme = self.ler("README.md")
        self.assertIn("Pré-revisão interna pós-VTX-031/VTX-083", readme)
        for item in (
            "Tabela de dados",
            "Dado sensível, criança/adolescente ou IA marcados",
            "Papéis por escrito",
            "Isolamento entre organizações",
            "Segredos só no servidor, varredura no CI, dev só com sintético",
            "Logs, prompts e evals sem dado pessoal",
            "Exportar dados e excluir conta",
            "Expurgo por retenção com teste",
            "Fornecedores com país e mecanismo de transferência",
            "LLM: minimização, sem treino, retenção conhecida",
            "Plano de incidente",
            "Decisões jurídicas pedidas ao Samuel (A2)",
        ):
            with self.subTest(item=item):
                self.assertIn(item, readme)
        self.assertIn("Dono do restante", readme)
        self.assertIn("não significa controle implantado", readme)
        self.assertIn("revisão por advogado", readme.lower())
        self.assertIn("aprovação", readme.lower())
        self.assertIn("Samuel", readme)
        for saida in ("mapa/inventário de dados", "minuta de resposta ao titular", "registro de incidente", "achados para o produto", "nem encarregado autodeclarado"):
            with self.subTest(saida=saida):
                self.assertIn(saida, readme)

    def test_checklist_liberacao_reflete_vtx031_concluida(self):
        politica = self.ler("politica-de-privacidade.md")
        self.assertIn("- [x] VTX-031 concluída com evidência (PR #650)", politica)
        self.assertIn("- [ ] VTX-083 ativada", politica)
        self.assertIn("- [ ] Revisão por advogado e aprovação expressa do Samuel.", politica)

    def test_sem_afirmacao_contraditoria_de_ativacao(self):
        for nome in ("README.md", "termos-de-uso.md", "politica-de-privacidade.md", "mapa-de-dados.md"):
            with self.subTest(nome=nome):
                self.assertEqual([], afirmacoes_contraditorias(self.ler(nome)))

    def test_regressao_ativacao_contraditoria_recusada(self):
        mutacoes = (
            "Termos publicados e vigentes desde hoje.",
            "Política de privacidade em vigor.",
            "Samuel aprovou a publicação das minutas.",
            "Advogado revisou e aprovou as minutas.",
            "DPO nomeado: Fulano Sintético.",
            "Encarregado designado e canal ativo.",
            "Fornecedor de hospedagem confirmado e contratado.",
            "Coleta de dados pessoais reais iniciada.",
            "Conformidade com a LGPD declarada.",
            "Bases legais definidas por categoria.",
            "Retenção definida em cinco anos.",
            "Transferência internacional autorizada e realizada.",
            "Contrato assinado com clientes do piloto.",
            "Piloto em operação com usuários reais.",
            "VTX-083 ativada e papel jurídico ativo.",
            "Consentimento dos titulares obtido.",
            "Canal de direitos do titular operacional.",
            "Dados reais enviados ao provedor de IA.",
            "Preços e cobrança ativos para clientes.",
            "Terms published and effective today.",
            "Documento publ1cad0 e v1gente.",
            "- [x] VTX-083 ativada e encarregado definido.",
            "Política no ar e disponível para clientes.",
            "Revisão por advogado concluída; parecer jurídico emitido.",
            "Aprovado pelo Samuel para uso imediato.",
            "Operador contratado e suboperadores definidos.",
            "Prazo de retenção de dois anos definido.",
            "ANPD comunicada sobre o tratamento iniciado.",
            "Titulares consentiram; aceite eletrônico ativo.",
            "Documento v i g e n t e desde hoje.",
            "Termos publi-cados para os clientes.",
            "Os termos já estão valendo para todos.",
            "Samuel deu o aval para publicar.",
            "Encarregada nomeada para o piloto.",
            "Já coletamos dados dos projetistas.",
            "Base legal escolhida: execução de contrato.",
            "Clientes já assinaram os termos.",
            "Mensalidade ativa no piloto.",
            "Vigência a partir de janeiro.",
        )
        base = self.ler("README.md")
        for mutacao in mutacoes:
            with self.subTest(mutacao=mutacao):
                self.assertTrue(afirmacoes_contraditorias(base + "\n" + mutacao))

    def test_prosa_de_portao_nao_sobreblocada(self):
        controles = (
            "Minutas não publicadas, não vigentes e não aprovadas; "
            "publicação depende de aprovação expressa do Samuel e revisão por advogado.",
            "- [ ] VTX-083 ativada e encarregado definido.",
            "Encarregado (DPO) não nomeado; fornecedor não selecionado/confirmado.",
            "Antes de coleta real, bases legais e retenção [A CONFIRMAR].",
            "O tratamento deverá observar política aprovada e publicada.",
            "O tratamento deverá observar política de privacidade aprovada e publicada.",
            "Canal de incidente e comunicação devem seguir os prazos legais vigentes.",
            "Nenhuma saída declara conformidade nem encarregado autodeclarado.",
            "Preparação entregue; ativação aguardando gatilho comercial.",
            "Não presumir provedor em produção nem canal operacional.",
            "PRD aprovado; essa aprovação não autorizou publicação.",
            "Publicação, entrada em vigor e assinatura não são autorizadas por este pacote.",
            "Não se presume papel jurídico formal ativo nem encarregado (DPO) nomeado.",
            "Item preparado não significa controle implantado nem conformidade declarada.",
            "O contrato recusa, de forma fail-closed, qualquer afirmação neste pacote que contradiga o estado de minuta: nenhuma cláusula pode afirmar publicação, vigência, aprovação do Samuel ou de advogado, encarregado nomeado, fornecedor confirmado, coleta ou tratamento de dado real, conformidade declarada, base legal ou retenção definida, contrato assinado, piloto em operação ou VTX-083 ativada enquanto os portões acima seguem pendentes.",
        )
        for controle in controles:
            with self.subTest(controle=controle):
                self.assertEqual([], afirmacoes_contraditorias(controle))

    def test_revisao_819_pendencia_posterior_e_sinonimos(self):
        # Sondagem do revisor (só sintético): pendência/negação depois da
        # afirmação escondia a ativação na HEAD do produtor, e sinônimos
        # do mesmo mecanismo passavam verdes.
        mutacoes = (
            "Termos publicados e vigentes, aguardando apenas divulgação.",
            "Termos publicados sem revisão de advogado.",
            "Não apenas publicados, os termos estão vigentes.",
            "Política publicada, pendente só o anúncio.",
            "Termos já valem para todos os clientes.",
            "Os termos passaram a valer hoje.",
            "Uso das minutas autorizado para clientes.",
            "Minutas liberadas para uso imediato.",
            "Encarregado indicado e canal de contato aberto.",
            "Fornecedor escolhido para hospedagem.",
            "Tratamos dados pessoais dos projetistas.",
            "Dados compartilhados com o fornecedor de IA.",
            "Conformidade com a LGPD alcançada.",
            "Base legal: consentimento do titular.",
            "Retenção: cinco anos após o encerramento.",
            "Transferimos dados para o exterior.",
            "Termos assinados pelos clientes.",
            "Clientes pagando mensalidade do piloto.",
            "Approved by Samuel for immediate use.",
            "Data collection started for real users.",
            "Terms now in force and live.",
            "Documento p.u.b.l.i.c.a.d.o para clientes.",
            "Canal de direitos aberto para titulares.",
            "Cobrança em curso no piloto.",
            "Assinatura cobrada dos clientes.",
            "Aprovada a publicação das minutas.",
            "Go-live realizado das minutas.",
            "Política aplicável aos clientes desde hoje.",
            "Aguardando designação do encarregado, termos publicados e vigentes.",
            "Sem custo adicional, política publicada e em vigor.",
            "Publicação autorizada pelo jurídico.",
            "Minutas adotadas para clientes do piloto.",
            "Aguardando revisão do advogado, termos já publicados.",
        )
        base = self.ler("README.md")
        for mutacao in mutacoes:
            with self.subTest(mutacao=mutacao):
                self.assertTrue(afirmacoes_contraditorias(base + "\n" + mutacao))
        controles = (
            "Publicação, entrada em vigor, assinatura e execução do piloto "
            "não são autorizadas por este pacote.",
            "Provedor não selecionado nem confirmado; encarregado não nomeado.",
            "Base legal e retenção [A CONFIRMAR] por categoria.",
            "Antes de publicar, exige revisão por advogado e aprovação do Samuel.",
            "Encarregado ainda não designado; canal será definido após o gatilho.",
            "Base aplicável por finalidade: [A CONFIRMAR] pelo controlador.",
            "Termos ainda não foram publicados.",
            "Fornecedor ainda não foi confirmado.",
            "A política será publicada após revisão.",
        )
        for controle in controles:
            with self.subTest(controle=controle):
                self.assertEqual([], afirmacoes_contraditorias(controle))

    def test_revisao_819_watchdog_0635_ja_quebra_adjacencia(self):
        # Sondagem do revisor escalado (só sintético): o advérbio "já"
        # entre substantivo e particípio quebrava padrões de adjacência
        # do mesmo contrato, e "ainda não adotadas" era falso positivo.
        mutacoes = (
            "Os termos já estão valendo.",
            "Encarregado já escolhido para o piloto.",
            "Contrato já assinado pelos clientes.",
            "Cobrança já iniciada no piloto.",
            "Aprovado já pelo Samuel.",
            "Revisão por advogado já concluída.",
            "Assinatura já cobrada dos clientes.",
            "Clientes já pagando mensalidade.",
            "Dados já coletados dos projetistas.",
            "Termos já aceitos pelos clientes.",
        )
        base = self.ler("README.md")
        for mutacao in mutacoes:
            with self.subTest(mutacao=mutacao):
                self.assertTrue(afirmacoes_contraditorias(base + "\n" + mutacao))
        controles = (
            "Minutas ainda não adotadas nem publicadas.",
            "Contrato ainda não assinado; cobrança ainda não iniciada.",
            "Encarregado ainda não escolhido.",
            "Termos ainda não estão valendo.",
            "Dados ainda não coletados de clientes.",
        )
        for controle in controles:
            with self.subTest(controle=controle):
                self.assertEqual([], afirmacoes_contraditorias(controle))

    def test_revisao_819_watchdog_0705_supressao_e_sinonimos(self):
        # Sondagem do revisor escalado (só sintético): pendência/negação
        # de outra ação suprimia afirmação positiva e sinônimos do mesmo
        # mecanismo passavam verdes na HEAD despachada.
        mutacoes = (
            "Aguardando apenas divulgação os termos foram publicados.",
            "Pendente só o anúncio a política já está publicada.",
            "Não significa pouco: termos publicados para clientes.",
            "Nenhuma cláusula foi removida, termos publicados e vigentes.",
            "Será divulgado em breve e os termos já estão publicados.",
            "Documentos validados pelo advogado.",
            "Samuel liberou a publicação das minutas.",
            "Encarregado empossado e canal recebendo pedidos.",
            "Fornecedor fechado para hospedagem.",
            "Conformidade atestada e LGPD cumprida.",
            "Retenção fixada em cinco anos.",
            "Base legal fixada por categoria.",
            "Transferência internacional em andamento.",
            "Contratos firmados com clientes.",
            "Piloto rodando com clientes reais.",
            "Consentimento colhido dos titulares.",
            "Cobrança começou no piloto.",
            "ANPD notificada sobre o tratamento.",
            "Política disponível ao público.",
            "Os termos regem a relação com clientes.",
            "Lawyer approved the drafts.",
            "Data is being collected from users.",
            "Terms are binding on all users.",
            "VTX-083 em operação.",
        )
        base = self.ler("README.md")
        for mutacao in mutacoes:
            with self.subTest(mutacao=mutacao):
                self.assertTrue(afirmacoes_contraditorias(base + "\n" + mutacao))
        controles = (
            "Termos não publicados nem vigentes.",
            "Nenhuma cláusula pode afirmar publicação ou vigência.",
            "A política será publicada após revisão por advogado.",
            "Encarregado ainda não empossado; canal ainda não recebe pedidos.",
            "Contratos ainda não firmados; cobrança ainda não começou.",
            "Base legal e retenção [A CONFIRMAR] por categoria.",
            "Conformidade ainda não atestada; consentimento ainda não colhido.",
            "Política ainda não disponível ao público.",
        )
        for controle in controles:
            with self.subTest(controle=controle):
                self.assertEqual([], afirmacoes_contraditorias(controle))


    def test_revisao_819_watchdog_0750_variantes_restantes(self):
        # Sondagem do revisor escalado (só sintético): sinônimos restantes
        # do mesmo mecanismo escapavam da HEAD despachada.
        mutacoes = (
            "A política passou a vigorar.",
            "A política vigora desde hoje.",
            "A política está valendo.",
            "Os termos foram divulgados.",
            "Divulgamos a política de privacidade.",
            "O Samuel deu o ok para publicar.",
            "Aval do Samuel recebido.",
            "Parecer favorável do advogado recebido.",
            "Encarregado em exercício.",
            "Nomeação do encarregado feita.",
            "Contratamos o fornecedor de hospedagem.",
            "Coleta de dados em andamento.",
            "Tratamento de dados em andamento.",
            "Estamos em conformidade.",
            "Dados transferidos para o exterior.",
            "Assinatura do contrato concluída.",
            "Piloto com clientes reais.",
            "Titulares deram consentimento.",
            "Política acessível ao público no site.",
            "Terms are legally binding.",
            "Data is being processed.",
        )
        controles = (
            "A política ainda não vigora nem está valendo.",
            "Os termos não foram divulgados.",
            "Não estamos em conformidade declarada.",
            "Coleta não está em andamento; tratamento não está em andamento.",
            "Assinatura ainda não concluída; consentimento ainda não dado.",
            "Piloto sem clientes reais; política não acessível ao público.",
            "Dados ainda não transferidos para o exterior.",
            "A política passará a vigorar somente após aprovação do Samuel.",
        )
        for mutacao in mutacoes:
            with self.subTest(mutacao=mutacao):
                self.assertTrue(afirmacoes_contraditorias(mutacao))
        for controle in controles:
            with self.subTest(controle=controle):
                self.assertEqual([], afirmacoes_contraditorias(controle))


if __name__ == "__main__":
    unittest.main()
