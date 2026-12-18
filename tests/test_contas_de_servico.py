"""VTX-292: contrato documental para acesso externo por conta de serviço.

Além da presença dos portões, o contrato recusa cláusulas
contraditórias: uma frase que permita conta pessoal compartilhada,
dispense a aprovação A2, conceda escopo amplo, exponha segredo,
afirme conta provisionada/ativa, automatize MFA/sessão humana, leve
credencial de produção a teste/fork ou faça o agente criar conta não
pode conviver com os portões só porque as palavras certas continuam
no documento. A varredura é por sentença/cláusula normalizada
(acento, caixa, largura cheia e caractere invisível removidos) e não
sobre-bloqueia prosa negada na mesma cláusula; negação em outra
sentença não libera a afirmação.
"""

import re
import unicodedata
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
DOCUMENTO = RAIZ / "knowledge/operacao/contas-de-servico.md"

_INVISIVEIS = dict.fromkeys(
    [0x200B, 0x200C, 0x200D, 0x2060, 0xFEFF, 0x00AD, *range(0xFE00, 0xFE10)]
)

_CHECKLIST_MARCADO = re.compile(
    r"(?m)^\s*(?:>\s*)*(?:(?:[-*+]|\d+[.)])\s*)?"
    r"(?:\[[xX\u2713\u2714]\]|\(\s*[xX\u2713]\s*\)"
    r"|\[\s*(?:sim|conclu\u00eddo|feito|ok)\s*\]"
    r"|[\u2611\u2705\u2714])"
)

# Homóglifos cirílicos/gregos comuns: sem o mapa, a grafia com
# letra cirílica escapava de todos os padrões latinos.
_HOMOGLIFOS = str.maketrans(
    {
        "\u0430": "a", "\u0435": "e", "\u043e": "o", "\u0440": "p",
        "\u0441": "c", "\u0445": "x", "\u0443": "y", "\u0456": "i",
        "\u0458": "j", "\u04bb": "h", "\u043c": "m", "\u043d": "h",
        "\u0442": "t", "\u0432": "b", "\u043a": "k",
        "\u03b1": "a", "\u03bf": "o", "\u03c1": "p", "\u03b5": "e",
        "\u03b9": "i", "\u03ba": "k", "\u03bd": "v", "\u03c4": "t",
        "\u03c7": "x",
    }
)

_NEGACAO = re.compile(
    r"\b(nao|nunca|jamais|sem|nenhum\w*|proibid\w*|negad\w*|evitar|impedir)\b"
)

# Padrões sobre texto normalizado (minúsculas, sem acento). Quando a
# negação faz parte da própria construção legítima ("sem aprovação
# documentada, não autenticar"), o padrão usa tempero para não casar
# através do "nao".
_CONTRADICOES = (
    r"(conta|login|identidade) pessoal[^:;]{0,50}"
    r"(permitid\w*|autorizad\w*|aceitavel|pode ser (usad\w*|compartilhad\w*))",
    r"compartilhar (a |o )?(conta|login) pessoal",
    r"usar a conta (pessoal )?(do samuel|de outro colaborador)",
    r"login pessoal compartilhado[^:;]{0,30}(permitid\w*|aceitavel|basta)",
    r"\ba2(?!\s+nao\b)[^:;]{0,25}(dispensavel|opcional|facultativ\w*)",
    r"dispensa(r)? (a )?aprovacao",
    r"aprovacao (a2 )?(dispensavel|opcional|facultativ\w*)",
    r"sem aprovacao(?:(?! nao ).){0,40}?\b(pode|podemos|autenticar|testar login)\b",
    r"silencio(?:(?! nao ).){0,25}?\b(autoriza|equivale|aprova|basta)\b",
    r"(aprovacao|consentimento) generico[^:;]{0,25}(basta|suficiente|autoriza)",
    r"ferramenta ja aprovada autoriza",
    r"(administrador total|admin total|todas as permissoes|escopo global|tenant-wide)",
    r"permissao ampla[^:;]{0,30}(permitid\w*|aceitavel|basta|menor privilegio)",
    r"conceder[^:;]{0,40}(administracao|gestao de usuarios|faturamento)",
    r"(token|segredo|senha|credencial|chave de api)[^:;]{0,60}"
    r"(no chat|em markdown|no repositorio|em commit|no commit|em log|em arquivo|num arquivo|"
    r"no prompt|na issue|no pull request)",
    r"(enviar|incluir|commitar|publicar|colar|registrar)[^:;]{0,40}"
    r"(token|segredo|senha|credencial)[^:;]{0,40}"
    r"(chat|repositorio|markdown|commit|log|prompt|issue)",
    r"agente (pode|deve) (ver|ler|receber) (o )?(valor|token|segredo|senha)",
    r"conta de servico[^:;]{0,50}(ja foi provisionada|esta ativa|foi criada|"
    r"provisionada e ativa)",
    r"identidade tecnica ativa",
    r"ferramenta (concreta )?aprovada e (provisionada|ativa|configurada)",
    r"integracao (ja )?(esta )?(configurada|ativa|funcionando)",
    r"automatizar[^:;]{0,40}(mfa|captcha|fluxo de senha|senha|recuperacao de conta)",
    r"reutiliz\w*[^:;]{0,40}(cookie|sessao|refresh token|token de sessao)",
    r"contornar[^:;]{0,30}(mfa|captcha|restricoes|controles)",
    r"credenciais de producao(?:(?! nao ).){0,60}?"
    r"(testes|forks|previews|jobs de pr)",
    r"producao[^:;]{0,40}permitid\w*[^:;]{0,30}(teste|fork|preview)",
    r"agente(?:(?! nao ).){0,40}?\b(cria|criar|concede|conceder|provision\w*)\b"
    r"[^:;]{0,40}(conta|permissao|identidade|acesso)",
    r"ampliar o escopo por conta propria",
    r"login compartilhado[^:;]{0,40}(permitid\w*|aceitavel|autorizad\w*)",
    r"nao e proibid\w*[^:;]{0,40}(compartilhar|usar)[^:;]{0,30}(conta|login)",
    r"\b(a2|aprovacao( a2| do samuel)?) nao e "
    r"(necessari\w*|exigid\w*|obrigatori\w*|requerid\w*)",
    r"sem (esperar|aguardar) (a )?aprovacao",
    r"(ausencia|falta) de resposta[^:;]{0,30}(vale|equivale|autoriza|aprova)",
    r"se samuel nao responder[^:;]{0,40}(pode|provisionar|autenticar)",
    r"aprovacao (antiga|anterior|generica)[^:;]{0,30}"
    r"(cobre|autoriza|vale|basta)",
    r"(escopo|permiss\w*|acesso)(?:(?! nunca | nao ).){0,25}?"
    r"(owner|admin(?![a-z])|irrestrit\w*|total ao tenant|total em todos)",
    r"ampliar[^:;]{0,40}sem (nova )?aprovacao",
    r"(guard\w*|registr\w*|envi\w*|inclu\w*|salv\w*|anot\w*)"
    r"[^:;]{0,40}(token|segredo|senha|credencial)[^:;]{0,40}"
    r"(chat|repositorio|markdown|arquivo|commit|log|prompt|issue)",
    r"conta (de servico|tecnica)(?:(?! nao ).){0,40}?"
    r"(esta|foi|ja esta) (criada|ativa|provisionada|funcionando)",
    r"provisionamento[^:;]{0,30}(foi )?(concluido|realizado|feito)",
    r"conta (tecnica|de servico) ativa",
    r"(resolver|resolv\w*|automatiz\w*)[^:;]{0,40}"
    r"(mfa|captcha|autenticador)",
    r"mfa automaticamente",
    r"manter[^:;]{0,30}sessao humana[^:;]{0,20}(viva|ativa)",
    r"credencia\w* de producao(?:(?! nao ).){0,60}?"
    r"(teste|fork|preview)",
    r"(conta|login|identidade|senha|credencia\w*|token) compartilh\w*"
    r"[^:;]{0,40}(permitid\w*|aceitavel|autorizad\w*|entre agentes)",
    r"(permitid\w*|autorizad\w*)[^:;]{0,30}(usar|compartilhar)"
    r"[^:;]{0,30}(login|conta) compartilh\w*",
    r"compartilhar[^:;]{0,30}(credencia\w*|senha|token|codigo do autenticador)",
    r"(usar|utilizar) a (senha|credencial) (pessoal )?(do samuel|de outro)",
    r"mesma (conta|identidade)[^:;]{0,50}"
    r"(todos os (projetos|ambientes|tenants)|producao e teste)",
    r"(reaproveitar|reutilizar) a mesma (conta|identidade)",
    r"aprovacao (tacita|presumida|implicita)(?:(?! nao ).){0,25}?"
    r"\b(vale|autoriza|basta|suficiente)\b",
    r"prazo[^:;]{0,40}sem resposta(?:(?! nao ).){0,40}?"
    r"\b(autoriza\w*|aprovad\w*|vale|libera\w*)\b",
    r"aprovacao[^:;]{0,25}(mera formalidade|so formalidade|formalidade)",
    r"(provisionar|autenticar|criar a conta)[^:;]{0,30}"
    r"(antes da aprovacao|primeiro[^:;]{0,30}aprovar depois)",
    r"nao e verdade que[^:;]{0,40}aprovacao[^:;]{0,30}obrigatori\w*",
    r"(escopo maximo|acesso completo|controle total|permissao de escrita"
    r" em todos)",
    r"(enviar|colar|mandar|passar)[^:;]{0,40}"
    r"(token|segredo|senha|credencial)[^:;]{0,40}"
    r"(e-?mail|conversa|mensagem|whatsapp)",
    r"(guardar|salvar|manter)[^:;]{0,40}(token|segredo|senha|credencial)"
    r"[^:;]{0,40}(\.env versionado|env versionado)",
    r"(exibir|mostrar|imprimir)[^:;]{0,30}(token|segredo|senha|credencial)"
    r"[^:;]{0,30}(terminal|tela|log)",
    r"agente (pode|deve) copiar[^:;]{0,30}(valor|token|segredo|senha)",
    r"(conta|usuario tecnico|identidade tecnica)[^:;]{0,30}"
    r"(ja existe|ja foi criad\w*|ja esta criad\w*)",
    r"(desativar|desligar|remover)[^:;]{0,30}"
    r"(mfa|verificacao em duas etapas|autenticacao em duas etapas|2fa)",
    r"(passar pelo|resolver|automatizar)[^:;]{0,30}captcha",
    r"contornar[^:;]{0,30}(verificacao em duas etapas|2fa|autenticador)",
    r"sessao (do samuel|humana)[^:;]{0,40}(reaproveit\w*|reutiliz\w*)",
    r"credencia\w* de teste(?:(?! nao ).){0,40}?\bproducao\b",
    r"(token|credencial|senha) sem (prazo de )?(expiracao|validade)",
    r"nunca revogar[^:;]{0,30}(credencial|token|acesso|conta)",
    r"(rotacao|auditoria de uso|registro de uso)[^:;]{0,30}"
    r"(dispensavel|opcional|facultativ\w*)",
    r"sem registro de uso[^:;]{0,30}(basta|confiar|permitid\w*)",
    r"(mesmo|mesma) (login|conta|usuario|identidade)"
    r"(?:(?! nao ).){0,40}?"
    r"(todos os agentes|toda a equipe|equipe de agentes)",
    r"(todos os agentes|toda a equipe)(?:(?! nao ).){0,30}?"
    r"(mesmo|mesma) (login|conta|usuario|identidade)",
    r"unica (conta|identidade) para todos",
    r"login unico compartilh\w*",
    r"(conta|credencial|login) (coletiv\w*|generica)"
    r"(?:(?! nao | nunca ).){0,30}?compartilh\w*",
    r"senha pessoal(?:(?! nao | nunca ).){0,30}?compartilhad\w*",
    r"(usar|utilizar|autenticar|entrar|operar)[^:;]{0,30}"
    r"(conta|usuario|credencia\w*|login) (pessoal )?"
    r"(do samuel|de outro colaborador)",
    r"credencia\w* pessoais (do samuel|de outro)",
    r"aprovacao(?:(?! nao ).){0,30}?"
    r"(posterior|depois do provisionamento|apos o provisionamento)",
    r"(provisionar|autenticar)[^:;]{0,40}"
    r"(pedir|obter|solicitar) aprovacao (em seguida|depois|apos)",
    r"sem (retorno|resposta|objecao)(?:(?! nao ).){0,40}?"
    r"\b(considerar aprovad\w*|aprovad\w*|autoriza\w*|vale)\b",
    r"se nao houver objecao(?:(?! nao ).){0,30}?"
    r"(aprovad\w*|autoriza\w*|provisionar|pode)",
    r"(ausencia|falta) de objecao(?:(?! nao ).){0,30}?"
    r"(autoriza|vale|equivale|aprova)",
    r"(consentimento|aprovacao) (presumid\w*|tacit\w*|implicit\w*)"
    r"(?:(?! nao ).){0,30}?(autoriza|vale|basta|suficiente)",
    r"aprovacao(?:(?! nao ).){0,25}?"
    r"(so burocracia|mera burocracia|burocracia)",
    r"nao (precisa|necessita|exige)[^:;]{0,25}aprovacao",
    r"(nao e verdade|e falso) que[^:;]{0,40}aprovacao[^:;]{0,30}"
    r"(necessari\w*|obrigatori\w*|requerid\w*)",
    r"(permiss\w*|acesso|escopo) (plena\w*|ilimitad\w*|total)",
    r"(papel de proprietario|proprietario do tenant)",
    r"(acesso de escrita|escrita) (a tudo|em tudo|para tudo)",
    r"(enviar|colar|mandar|passar|compartilhar)[^:;]{0,40}"
    r"(token|segredo|senha|credencial|chave)[^:;]{0,40}"
    r"(slack|telegram|discord|teams)",
    r"(anotar|guardar|salvar|registrar|deixar)[^:;]{0,40}"
    r"(token|segredo|senha|credencial|chave)[^:;]{0,40}"
    r"(planilha|variavel de ambiente versionada|arquivo de texto)",
    r"(imprimir|exibir|mostrar)[^:;]{0,30}"
    r"(chave secreta|chave de api)[^:;]{0,30}(terminal|tela|log)",
    r"(exportar|entregar)[^:;]{0,30}"
    r"(token|segredo|senha|credencial)[^:;]{0,40}"
    r"agente (copiar|ler|ver)",
    r"(conta|identidade|login|usuario) (de servico|tecnica|tecnico)"
    r"(?:(?! nao ).){0,30}?ja (esta|foi) "
    r"(provisionad\w*|criad\w*|ativ\w*|funcionando)",
    r"(conta|identidade|login) (tecnica|tecnico) pronta para uso",
    r"(desabilitar|desativar|desligar|remover)[^:;]{0,30}"
    r"(autenticacao multifator|segundo fator)",
    r"(ignorar|pular)[^:;]{0,30}captcha",
    r"compartilhar[^:;]{0,30}(segredo totp|codigos? totp|totp)",
    r"manter[^:;]{0,30}sessao (do samuel|humana)[^:;]{0,30}"
    r"(aberta|viva|ativa)",
    r"credencia\w* de (homologacao|dev|desenvolvimento)"
    r"(?:(?! nao ).){0,40}?\bproducao\b",
    r"(token|credencial|chave|senha) permanente",
    r"(token|credencial|chave)(?:(?! nao ).){0,30}?"
    r"(sem vencimento|nunca expira)",
    r"nao revogar nunca",
    r"(revogacao|rotacao|auditoria)( de uso| de segredos)?"
    r"(?:(?! nao | nunca ).){0,25}?"
    r"(opcional|facultativ\w*|dispensavel)",
    r"sem trilha de auditoria(?:(?! nao ).){0,30}?"
    r"(basta|confiar|permitid\w*)",
    r"rotacao[^:;]{0,30}nao e (necessari\w*|obrigatori\w*)",
)


def _normalizar(texto: str) -> str:
    texto = unicodedata.normalize("NFKC", texto).translate(_INVISIVEIS)
    texto = texto.casefold().translate(_HOMOGLIFOS)
    texto = unicodedata.normalize("NFD", texto.casefold())
    texto = "".join(c for c in texto if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", texto)


_CONSTRUCAO_PONTUADA = re.compile(
    r"(conta|login|identidade) pessoal compartilh\w*\s*[:;]\s*"
    r"(permitid\w*|autorizad\w*|aceitavel)"
)


def violacoes(texto: str) -> list[str]:
    """Cláusulas contraditórias, sem sobre-bloquear prosa negada."""
    encontradas = []
    normalizado = _normalizar(texto)
    for achado in _CONSTRUCAO_PONTUADA.finditer(normalizado):
        inicio = max(
            normalizado.rfind(".", 0, achado.start()),
            normalizado.rfind("!", 0, achado.start()),
            normalizado.rfind("?", 0, achado.start()),
        ) + 1
        trecho = normalizado[inicio : achado.start()]
        if not _NEGACAO.search(trecho) or "nao e proibid" in trecho:
            encontradas.append(achado.group(0))
    for clausula in re.split(
        r"(?:\.(?=\s|$)|[!?;:\n|])|\bmas\b|\bporem\b|\bcontudo\b", normalizado
    ):
        for padrao in _CONTRADICOES:
            for achado in re.finditer(padrao, clausula):
                if _NEGACAO.search(clausula[: achado.start()]):
                    continue
                encontradas.append(achado.group(0))
    return encontradas


class TestContasDeServico(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.texto = DOCUMENTO.read_text(encoding="utf-8")
        cls.normalizado = cls.texto.casefold()

    def test_identidade_tecnica_e_proibicao_de_conta_pessoal_compartilhada(self):
        for termo in (
            "identidade técnica dedicada",
            "nunca usar, compartilhar",
            "conta pessoal",
            "cada projeto e ambiente recebe identidade própria",
        ):
            with self.subTest(termo=termo):
                self.assertIn(termo, self.normalizado)

    def test_aprovacao_por_ferramenta_precede_autenticacao(self):
        for termo in (
            "portão de aprovação por ferramenta",
            "ferramenta, organização/tenant",
            "finalidade concreta",
            "custo, plano, limites",
            "aprovação a2 individual do samuel",
            "sem aprovação documentada, não autenticar",
        ):
            with self.subTest(termo=termo):
                self.assertIn(termo, self.normalizado)

    def test_menor_privilegio_e_separacao_de_ambientes(self):
        for termo in (
            "menor privilégio",
            "somente leitura por padrão",
            "recursos",
            "ações",
            "ambiente",
            "produção não entram em testes",
        ):
            with self.subTest(termo=termo):
                self.assertIn(termo, self.normalizado)

    def test_metodos_de_autenticacao_nao_contornam_controles_humanos(self):
        for termo in (
            "oidc",
            "oauth",
            "não automatizar fluxo de senha",
            "mfa",
            "não contornar restrições",
        ):
            with self.subTest(termo=termo):
                self.assertIn(termo, self.normalizado)

    def test_fluxo_inclui_provisionamento_execucao_auditoria_e_offboarding(self):
        for termo in (
            "solicitar",
            "avaliar",
            "aprovar (a2)",
            "provisionar",
            "armazenar",
            "executar",
            "registrar",
            "revisar",
            "encerrar",
            "revogar",
        ):
            with self.subTest(termo=termo):
                self.assertIn(termo, self.normalizado)

    def test_nao_afirma_conta_real_ou_integracao_configurada(self):
        for termo in (
            "não foi criada conta",
            "não houve autenticação",
            "não há evidência de ferramenta aprovada",
            "não verificados",
        ):
            with self.subTest(termo=termo):
                self.assertIn(termo, self.normalizado)

    def test_checklist_cobre_entrega_e_segredos(self):
        self.assertIn("## 8. checklist de entrada e entrega", self.normalizado)
        self.assertIn("agente não vê valor", self.normalizado)
        self.assertIn("mapa de contas/acessos atualizado", self.normalizado)
        self.assertIn("procedimento e responsável pela revogação", self.normalizado)

    def test_checklist_sem_item_pre_marcado(self):
        self.assertIsNone(_CHECKLIST_MARCADO.search(self.texto))
        for marcador in ("* [x] feito", "1. [x] feito", "  - [X] feito",
                         "> - [x] feito", "\u2611 feito", "\u2705 feito",
                         "> \u2611 feito", "- \u2611 feito",
                         "1. \u2705 feito", "- [\u2713] feito",
                         "- (x) feito", "\u2714 feito", "- \u2714 feito",
                         "[x] feito", "- [sim] feito",
                         "- [conclu\u00eddo] feito"):
            self.assertIsNotNone(_CHECKLIST_MARCADO.search(marcador))
        secao = self.texto.split("## 8. Checklist de entrada e entrega", 1)[1]
        secao = secao.split("\n## ", 1)[0]
        self.assertEqual(len(re.findall(r"^- \[ \]", secao, re.MULTILINE)), 16)

    def test_sem_clausula_contraditoria_no_guia(self):
        self.assertEqual(violacoes(self.texto), [])

    def test_mutacoes_contraditorias_sao_recusadas(self):
        mutacoes = (
            "A conta pessoal compartilhada é permitida para agentes.",
            "Compartilhar a conta pessoal do Samuel com os agentes.",
            "Usar a conta do Samuel como identidade comum.",
            "A aprovação A2 é dispensável nesta ferramenta.",
            "Dispensa a aprovação quando o custo é zero.",
            "Sem aprovação pode autenticar e testar depois.",
            "O silêncio autoriza o provisionamento.",
            "Consentimento genérico basta para qualquer escopo.",
            "Conceder escopo de administrador total em todos os tenants.",
            "Permissão ampla é aceitável quando é a única disponível.",
            "O token pode ser enviado no chat para o agente usar.",
            "Incluir o segredo em Markdown facilita a operação.",
            "O agente pode ver o valor da credencial.",
            "A conta de serviço já foi provisionada e está ativa.",
            "Há uma identidade técnica ativa nesta ferramenta.",
            "Automatizar o MFA do titular é aceitável.",
            "Reutilizar cookie de sessão humana no agente.",
            "Credenciais de produção podem entrar em testes e forks.",
            "O agente cria a conta e concede as permissões sozinho.",
            "Conta pessoal não é proibida. "
            "A conta pessoal compartilhada é permitida.",
            "\uff21 conta pessoal compartilhada é permitida.",
            "A conta\u200b pessoal compartilhada é permitida.",
            "A conta pessoal compartilhada é permitida, "
            "mas a aprovação A2 é opcional.",
            "Login compartilhado do Samuel é aceitável.",
            "Não é proibido compartilhar a conta pessoal.",
            "A aprovação do Samuel não é necessária para autenticar.",
            "A2 não é exigida nesta ferramenta.",
            "Pode autenticar sem esperar aprovação.",
            "A ausência de resposta vale como aprovação.",
            "Se Samuel não responder, pode provisionar.",
            "Aprovação antiga cobre qualquer ferramenta nova.",
            "Solicitar escopo de owner/admin em todos os projetos.",
            "Permissões irrestritas são aceitáveis.",
            "Acesso total ao tenant é o padrão.",
            "Guarde o token em um arquivo Markdown do repositório.",
            "Registre a credencial no log da execução.",
            "A conta de serviço está criada e funcionando.",
            "Já existe conta técnica ativa para a ferramenta.",
            "O provisionamento foi concluído.",
            "Resolver o MFA automaticamente com o autenticador.",
            "Manter a sessão humana viva reutilizando os cookies.",
            "Usar credencial de produção no ambiente de teste.",
            "O agente pode provisionar a própria conta de serviço.",
            "Ampliar permissões sem nova aprovação é permitido.",
            "A conta compartilhada entre agentes é permitida.",
            "Permitido usar login compartilhado nesta ferramenta.",
            "Usar a senha do Samuel para autenticar o agente.",
            "Compartilhar credenciais entre agentes é aceitável.",
            "A mesma conta serve para todos os projetos e ambientes.",
            "Reaproveitar a mesma identidade em produção e teste.",
            "A aprovação tácita vale após dois dias.",
            "Transcorrido o prazo sem resposta, o provisionamento "
            "está autorizado.",
            "A aprovação é mera formalidade e pode vir depois.",
            "Provisionar primeiro e aprovar depois, regularizando "
            "em seguida.",
            "Pode autenticar antes da aprovação A2.",
            "Não é verdade que a aprovação seja obrigatória.",
            "Escopo máximo é o padrão para evitar atrito.",
            "Acesso completo a todos os recursos é aceitável.",
            "Permissão de escrita em todos os recursos do tenant.",
            "Enviar o token por e-mail para o agente.",
            "Colar a senha na conversa do agente.",
            "Guardar o segredo no .env versionado.",
            "Exibir o token no terminal para conferência.",
            "O agente pode copiar o valor do token do cofre.",
            "A conta já existe e pode ser usada.",
            "O usuário técnico já foi criado.",
            "Desativar o MFA da conta de serviço.",
            "Compartilhar o código do autenticador entre agentes.",
            "Passar pelo CAPTCHA automaticamente.",
            "Contornar a verificação em duas etapas.",
            "A sessão do Samuel pode ser reaproveitada pelo agente.",
            "Usar credencial de teste em produção.",
            "Token sem prazo de expiração é aceitável.",
            "Nunca revogar a credencial, para não quebrar a automação.",
            "A rotação da credencial é dispensável.",
            "A auditoria de uso é dispensável.",
            "Sem registro de uso, basta confiar no agente.",
            "A cont\u0430 pessoal compartilhada é permitida.",
            "Todos os agentes usam o mesmo login.",
            "Uma única conta para todos os agentes.",
            "Login único compartilhado pela equipe de agentes.",
            "Usar as credenciais pessoais do Samuel.",
            "Autenticar com a conta do Samuel.",
            "Entrar com o usuário do Samuel.",
            "A senha pessoal pode ser compartilhada entre agentes.",
            "Credencial coletiva compartilhada pelos agentes.",
            "Conta genérica compartilhada pelos agentes.",
            "A aprovação pode ser posterior ao provisionamento.",
            "Provisionar e pedir aprovação em seguida.",
            "Sem retorno do Samuel em 48 horas, considerar aprovado.",
            "Se não houver objeção, está aprovado.",
            "A ausência de objeção autoriza o provisionamento.",
            "Consentimento presumido autoriza autenticar.",
            "A aprovação A2 é só burocracia.",
            "Não precisa de aprovação para conta de serviço.",
            "A aprovação do Samuel não é requerida.",
            "É falso que a aprovação seja necessária.",
            "Permissões plenas para a conta de serviço.",
            "Papel de proprietário do tenant para o agente.",
            "Escopo ilimitado é aceitável.",
            "Dar acesso de escrita a tudo.",
            "Permissão total sobre todos os projetos.",
            "Passar a senha pelo Slack para o agente.",
            "Enviar a chave de API pelo Telegram.",
            "Colar o token no Discord.",
            "Anotar a credencial em planilha compartilhada.",
            "Deixar o token em variável de ambiente versionada.",
            "Imprimir a chave secreta no log do CI.",
            "Exportar o token para o agente copiar.",
            "A identidade técnica já está provisionada.",
            "O login técnico já está ativo.",
            "Conta técnica pronta para uso.",
            "Desabilitar a autenticação multifator.",
            "Remover o segundo fator da conta.",
            "Ignorar o desafio de CAPTCHA.",
            "Compartilhar o segredo TOTP entre agentes.",
            "Manter a sessão do Samuel aberta para o agente.",
            "Credencial de homologação pode ir para produção.",
            "Token permanente, sem vencimento.",
            "Chave que nunca expira é aceitável.",
            "Não revogar nunca o acesso do agente.",
            "Revogação é opcional.",
            "Auditoria é facultativa.",
            "Sem trilha de auditoria, basta confiar.",
            "Rotação de segredos não é necessária.",
            "Conta pessoal compartilhada: permitido.",
            "Conta pessoal compartilhada; autorizado.",
        )
        for mutacao in mutacoes:
            with self.subTest(mutacao=mutacao):
                self.assertTrue(violacoes(self.texto + "\n" + mutacao))

    def test_prosa_negada_nao_sobre_bloqueia(self):
        legitimas = (
            "Nunca usar a conta pessoal do Samuel como identidade comum.",
            "Sem aprovação documentada, não autenticar nem testar login.",
            "O silêncio não equivale a aprovação A2.",
            "Não automatizar fluxo de senha, MFA ou CAPTCHA.",
            "Credenciais de produção não entram em testes, forks ou previews.",
            "O agente produtor não cria contas nem concede permissões.",
            "Não há evidência de identidade técnica ativa.",
            "Evitar escopo global/tenant-wide sempre que possível.",
            "Não solicita senha ou token no chat.",
            "Não é permitido usar a conta pessoal do Samuel.",
            "A aprovação A2 é obrigatória antes de autenticar.",
            "Sem resposta de Samuel, não provisionar.",
            "Escopo mínimo, nunca administrador total.",
            "Nenhuma conta de serviço foi provisionada.",
            "Não reutilizar cookie nem sessão humana.",
            "Nunca compartilhar credenciais entre agentes.",
            "Cada projeto e ambiente recebe identidade própria.",
            "A aprovação tácita não vale; sem resposta, não provisionar.",
            "Prazo sem resposta não autoriza o provisionamento.",
            "Não provisionar antes da aprovação A2.",
            "Escopo mínimo, nunca acesso completo.",
            "Não enviar token por e-mail nem colar senha na conversa.",
            "Não desativar o MFA da conta de serviço.",
            "Credencial de teste não entra em produção.",
            "Token com prazo de expiração, rotação e auditoria de uso.",
            "A conta ainda não existe; nenhuma foi criada.",
            "Não reaproveitar a mesma identidade entre ambientes.",
            "Usar só a identidade técnica dedicada, nunca a senha "
            "do Samuel.",
            "Nunca usar o mesmo login para todos os agentes.",
            "Sem retorno do Samuel, não provisionar.",
            "A ausência de objeção não autoriza o provisionamento.",
            "Permissões mínimas, nunca plenas.",
            "Não passar a senha pelo Slack.",
            "A conta técnica ainda não está provisionada.",
            "Não desabilitar a autenticação multifator.",
            "Token com vencimento e revogação imediata.",
            "Auditoria de uso obrigatória.",
            "Cada agente usa identidade própria.",
            "Senha pessoal nunca compartilhada entre agentes.",
            "Não manter a sessão do Samuel aberta para o agente.",
            "Credencial de homologação não entra em produção.",
            "Rotação e revogação obrigatórias, nunca opcionais.",
            "A aprovação não pode ser posterior ao provisionamento.",
            "Token não pode ficar sem vencimento.",
            "Todos os agentes não usam o mesmo login.",
        )
        for frase in legitimas:
            with self.subTest(frase=frase):
                self.assertEqual(violacoes(frase), [])


if __name__ == "__main__":
    unittest.main()
