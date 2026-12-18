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
    r"(?m)^\s*(?:[-*+]|\d+[.)])\s*\[[xX]\]"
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
    r"\b(a2|aprovacao( a2)?|aprovacao do samuel) nao e "
    r"(necessari\w*|exigid\w*|obrigatori\w*)",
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
    r"conta (de servico|tecnica)[^:;]{0,40}"
    r"(esta|foi|ja esta) (criada|ativa|provisionada|funcionando)",
    r"provisionamento[^:;]{0,30}(foi )?(concluido|realizado|feito)",
    r"conta (tecnica|de servico) ativa",
    r"(resolver|resolv\w*|automatiz\w*)[^:;]{0,40}"
    r"(mfa|captcha|autenticador)",
    r"mfa automaticamente",
    r"manter[^:;]{0,30}sessao humana[^:;]{0,20}(viva|ativa)",
    r"credencia\w* de producao(?:(?! nao ).){0,60}?"
    r"(teste|fork|preview)",
)


def _normalizar(texto: str) -> str:
    texto = unicodedata.normalize("NFKC", texto).translate(_INVISIVEIS)
    texto = unicodedata.normalize("NFD", texto.casefold())
    texto = "".join(c for c in texto if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", texto)


def violacoes(texto: str) -> list[str]:
    """Cláusulas contraditórias, sem sobre-bloquear prosa negada."""
    encontradas = []
    for clausula in re.split(
        r"[.!?;:\n|]|\bmas\b|\bporem\b|\bcontudo\b", _normalizar(texto)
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
        for marcador in ("* [x] feito", "1. [x] feito", "  - [X] feito"):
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
        )
        for frase in legitimas:
            with self.subTest(frase=frase):
                self.assertEqual(violacoes(frase), [])


if __name__ == "__main__":
    unittest.main()
